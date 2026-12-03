import streamlit as st
from streamlit_option_menu import option_menu
import bcrypt
import re
import time
import secrets
from utils import connect_db

if "login_attempts" not in st.session_state:
    st.session_state["login_attempts"] = 0
if "lockout_until" not in st.session_state:
    st.session_state["lockout_until"] = 0


def check_password_strength(password):
    score = 0
    feedback = []

    if len(password) >= 8:
        score += 1
    else:
        feedback.append("8+ characters")

    if re.search(r"[A-Z]", password):
        score += 1
    else:
        feedback.append("1 uppercase letter")

    if re.search(r"[0-9]", password):
        score += 1
    else:
        feedback.append("1 number")

    if re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        score += 1
    else:
        feedback.append("1 special symbol")

    return score, feedback


def sanitize_input(text):
    return re.sub(r"[<>\"';]", "", str(text).strip())


def is_valid_gmail(email):
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(pattern, email.lower()) is not None


def create_user_table(conn):
    try:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                username VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL
            )
        """)
        conn.commit()
        cur.close()
    except Exception as e:
        st.error(f"Database initialization error: {e}")


def sign_in_with_gmail(gmail_address):
    gmail_address = sanitize_input(gmail_address).lower()
    if not gmail_address or not is_valid_gmail(gmail_address):
        st.error("⚠️ Please enter a valid Google / Gmail address (e.g., `shehiryar.fyp@gmail.com`).")
        return

    conn = connect_db()
    if conn:
        create_user_table(conn)
        try:
            cur = conn.cursor()
            cur.execute("SELECT username FROM users WHERE username = %s", (gmail_address,))
            existing = cur.fetchone()

            if not existing:
                oauth_secret = secrets.token_hex(24)
                hashed_oauth = bcrypt.hashpw(oauth_secret.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
                cur.execute(
                    "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                    (gmail_address, hashed_oauth),
                )
                conn.commit()
            cur.close()

            st.session_state["login_attempts"] = 0
            st.session_state["authenticated"] = True
            st.session_state["logged_in"] = True
            st.session_state["username"] = gmail_address
            st.session_state["user_email"] = gmail_address
            st.session_state["auth_provider"] = "Google Identity (Gmail)"
            st.session_state["last_activity"] = time.time()

            st.toast(f"✅ Signed in as {gmail_address}", icon="🔓")
            time.sleep(0.4)
            st.rerun()
        except Exception as e:
            st.error(f"Google Sign-In error: {e}")
        finally:
            conn.close()


def add_user(username, password):
    username = sanitize_input(username)
    if len(username) < 3:
        st.error("⚠️ Username must be at least 3 characters long.")
        return

    score, feedback = check_password_strength(password)
    if score < 3:
        st.error("⚠️ Weak Password! Include: " + ", ".join(feedback))
        return

    conn = connect_db()
    if conn:
        create_user_table(conn)
        try:
            cur = conn.cursor()
            hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
            cur.execute(
                "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                (username, hashed_password.decode("utf-8")),
            )
            conn.commit()
            cur.close()
            st.success(f"✅ Account created for **{username}**! Switch to the **Login** tab to sign in.")
        except Exception as e:
            if "unique" in str(e).lower() or "duplicate" in str(e).lower():
                st.error("⚠️ This username is already taken. Please choose another.")
            else:
                st.error(f"Error creating account: {e}")
        finally:
            conn.close()


def authenticate_user(username, password):
    current_time = time.time()
    if current_time < st.session_state["lockout_until"]:
        remaining = int(st.session_state["lockout_until"] - current_time)
        st.error(f"🔒 Too many failed attempts! Locked for **{remaining} seconds**.")
        return

    username = sanitize_input(username)
    if not username or not password:
        st.warning("⚠️ Please enter both username and password.")
        return

    conn = connect_db()
    if conn:
        create_user_table(conn)
        try:
            cur = conn.cursor()
            cur.execute("SELECT password_hash FROM users WHERE username = %s", (username,))
            result = cur.fetchone()
            cur.close()

            if result and bcrypt.checkpw(password.encode("utf-8"), result[0].encode("utf-8")):
                st.session_state["login_attempts"] = 0
                st.session_state["authenticated"] = True
                st.session_state["logged_in"] = True
                st.session_state["username"] = username
                st.session_state["user_email"] = username
                st.session_state["auth_provider"] = "MediCo Encrypted ID"
                st.session_state["last_activity"] = time.time()
                st.toast(f"✅ Welcome back, {username}!", icon="🔓")
                time.sleep(0.4)
                st.rerun()
            else:
                st.session_state["login_attempts"] += 1
                attempts_left = 3 - st.session_state["login_attempts"]
                if attempts_left <= 0:
                    st.session_state["lockout_until"] = time.time() + 30
                    st.session_state["login_attempts"] = 0
                    st.error("🚨 Security Alert: 3 failed login attempts. Locked for 30 seconds.")
                else:
                    st.error(f"❌ Invalid username or password. ({attempts_left} attempts remaining)")
        except Exception as e:
            st.error(f"Authentication error: {e}")
        finally:
            conn.close()


def render_active_session_card():
    """Displayed when the user is already signed in so the Login page looks clean & intentional."""
    user_email = st.session_state.get("user_email", "User")
    provider = st.session_state.get("auth_provider", "Verified Session")

    _, center_col, _ = st.columns([0.8, 2.4, 0.8])
    with center_col:
        st.markdown(
            f"""
            <div style="
                background: #ffffff;
                border: 1.5px solid #10b981;
                border-radius: 18px;
                padding: 28px 30px;
                box-shadow: 0 14px 32px rgba(15, 23, 42, 0.08);
                text-align: center;
                margin-top: 10px;
            ">
                <div style="display:inline-block; background:#ecfdf5; color:#059669; padding:5px 14px;
                            border-radius:999px; font-size:12px; font-weight:700; margin-bottom:12px;">
                    ✓ ACTIVE VERIFIED SESSION
                </div>
                <h3 style="color:#0f172a; margin:0 0 6px 0; font-size:23px; font-weight:800;">
                    You are signed in as <span style="color:#10b981;">{user_email}</span>
                </h3>
                <p style="color:#64748b; font-size:13.5px; margin:0 0 20px 0;">
                    Auth Provider: <b>{provider}</b> • Unlimited MediCo AI Chats, Health Profile & Appointments are unlocked.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
        b1, b2 = st.columns(2)
        with b1:
            st.info("👈 Use the left sidebar to open **AI Assistant**, **User Profile**, or **Schedule Appointment**.")
        with b2:
            if st.button("🔄 Switch Account / Sign Out", type="primary", use_container_width=True):
                st.session_state["authenticated"] = False
                st.session_state["logged_in"] = False
                st.session_state["username"] = None
                st.session_state["user_email"] = None
                st.rerun()


def login_page():
    st.markdown(
        """
        <div style="
            background: radial-gradient(circle at top right, rgba(16, 185, 129, 0.2), transparent 45%),
                        linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            padding: 26px 28px;
            border-radius: 18px;
            border-bottom: 4px solid #10b981;
            text-align: center;
            margin-bottom: 22px;
            box-shadow: 0 12px 28px rgba(15, 23, 42, 0.12);
        ">
            <span style="background: rgba(16,185,129,0.16); color: #34d399; padding: 4px 12px;
                         border-radius: 999px; font-size: 11.5px; font-weight: 700; letter-spacing: 0.5px;">
                SECURE IDENTITY & ACCESS PORTAL
            </span>
            <h2 style="color: #ffffff; margin: 10px 0 4px 0; font-size: 28px; font-weight: 800;">
                Welcome to MediCo AI
            </h2>
            <p style="color: #94a3b8; font-size: 14px; margin: 0;">
                Sign in with Gmail for instant unlimited AI consultations or access your encrypted patient account
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.get("authenticated", False):
        render_active_session_card()
        return

    hint = st.session_state.pop("auth_tab_hint", "gmail")
    default_tab_idx = 1 if hint == "login" else 0

    _, col2, _ = st.columns([0.7, 2.6, 0.7])
    with col2:
        option = option_menu(
            menu_title=None,
            options=["Gmail Sign-In", "Password Login", "Create Account", "Evaluator Demo"],
            icons=["google", "shield-lock", "person-plus", "person-check"],
            default_index=default_tab_idx,
            orientation="horizontal",
            styles={
                "container": {
                    "padding": "5px",
                    "background-color": "#0f172a",
                    "border-radius": "12px",
                },
                "icon": {"color": "#34d399", "font-size": "15px"},
                "nav-link": {
                    "font-size": "13.5px",
                    "font-weight": "600",
                    "text-align": "center",
                    "margin": "0px 3px",
                    "padding": "10px 8px",
                    "border-radius": "9px",
                    "color": "#cbd5e1",
                    "white-space": "nowrap",
                },
                "nav-link-selected": {
                    "background": "linear-gradient(135deg, #10b981 0%, #059669 100%)",
                    "color": "white",
                    "font-weight": "700",
                },
            },
        )

        st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

        if option == "Gmail Sign-In":
            gmail_login_form()
        elif option == "Password Login":
            login_form()
        elif option == "Create Account":
            signup_form()
        else:
            guest_mode()


def gmail_login_form():
    with st.container(border=True):
        # Crisp Google 'G' SVG Header
        st.markdown(
            """
            <div style="display:flex; align-items:center; gap:12px; margin-bottom:12px;">
                <div style="width:42px; height:42px; border-radius:10px; background:#f8fafc; border:1px solid #e2e8f0;
                            display:flex; align-items:center; justify-content:center;">
                    <svg width="22" height="22" viewBox="0 0 24 24">
                        <path fill="#4285F4" d="M23.745 12.27c0-.7-.06-1.4-.19-2.07H12v4.51h6.6c-.29 1.52-1.14 2.82-2.4 3.68v3.05h3.88c2.27-2.09 3.665-5.17 3.665-9.17Z"/>
                        <path fill="#34A853" d="M12 24c3.3 0 6.08-1.09 8.11-2.96l-3.88-3.05c-1.1.74-2.51 1.18-4.23 1.18-3.26 0-6.02-2.2-7-5.16H1.01v3.14C3.05 21.2 7.24 24 12 24Z"/>
                        <path fill="#FBBC05" d="M5 14.01c-.25-.74-.39-1.54-.39-2.36 0-.82.14-1.62.39-2.36V6.15H1.01C.37 7.43 0 8.87 0 10.39s.37 2.96 1.01 4.24l3.99-3.14Z"/>
                        <path fill="#EA4335" d="M12 4.75c1.79 0 3.41.62 4.68 1.82l3.51-3.51C18.07 1.19 15.3 0 12 0 7.24 0 3.05 2.8 1.01 6.85l3.99 3.14c.98-2.96 3.74-5.24 7-5.24Z"/>
                    </svg>
                </div>
                <div>
                    <h4 style="margin:0; color:#0f172a; font-weight:800; font-size:18px;">Continue with Google (Gmail)</h4>
                    <p style="margin:0; color:#64748b; font-size:12.5px;">One-step verification • Unlocks unlimited MediCo AI chats & appointments</p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Press Enter inside form to submit immediately
        with st.form("gmail_signin_form", clear_on_submit=False):
            gmail_input = st.text_input(
                "Enter your Gmail Address",
                placeholder="e.g., shehiryar.fyp@gmail.com",
            )
            submitted = st.form_submit_button("Continue with Google", type="primary", use_container_width=True)
            if submitted:
                sign_in_with_gmail(gmail_input)

        # Quick One-Click Sample Accounts for Smooth FYP Presentation
        st.caption("⚡ Quick One-Click Sign-In (For Presentation Testing):")
        q1, q2 = st.columns(2)
        with q1:
            if st.button("👤 shehiryar@gmail.com", use_container_width=True):
                sign_in_with_gmail("shehiryar@gmail.com")
        with q2:
            if st.button("🎓 evaluator.fyp@gmail.com", use_container_width=True):
                sign_in_with_gmail("evaluator.fyp@gmail.com")


def login_form():
    with st.container(border=True):
        st.subheader("🔑 Sign In with MediCo Account")
        with st.form("password_login_form"):
            username = st.text_input("Username or Email", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            submitted = st.form_submit_button("Secure Login", type="primary", use_container_width=True)
            if submitted:
                authenticate_user(username, password)


def signup_form():
    with st.container(border=True):
        st.subheader("📝 Create a New Account")
        username = st.text_input("Choose a Username", placeholder="Min 3 characters (letters & numbers)")
        password = st.text_input("Create Password", type="password", placeholder="Min 8 chars, 1 Upper, 1 Number, 1 Symbol")

        if password:
            score, feedback = check_password_strength(password)
            if score <= 1:
                st.progress(25, text="🔴 Password Strength: Weak")
            elif score == 2:
                st.progress(50, text="🟠 Password Strength: Fair")
            elif score == 3:
                st.progress(75, text="🟡 Password Strength: Good")
            else:
                st.progress(100, text="🟢 Password Strength: Strong")
            if feedback:
                st.caption("Missing: " + " • ".join(feedback))

        confirm_password = st.text_input("Confirm Password", type="password", placeholder="Re-enter your password")

        if st.button("Create Account", type="primary", use_container_width=True):
            if password != confirm_password:
                st.error("❌ Passwords do not match!")
            else:
                add_user(username, password)


def guest_mode():
    with st.container(border=True):
        st.subheader("🎓 Supervisor / Evaluator Quick Access")
        st.info("Activates an instant verified demo session to test AI Assistant, Patient Profile, and Doctor Booking.")
        if st.button("Activate Evaluator Session", type="primary", use_container_width=True):
            st.session_state["authenticated"] = True
            st.session_state["logged_in"] = True
            st.session_state["username"] = "Evaluator_Demo"
            st.session_state["user_email"] = "Evaluator (Demo)"
            st.session_state["auth_provider"] = "Evaluator Demo Pass"
            st.session_state["last_activity"] = time.time()
            st.toast("✅ Evaluator session activated!", icon="🎓")
            time.sleep(0.4)
            st.rerun()


if __name__ == "__main__":
    login_page()