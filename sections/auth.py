import streamlit as st
from streamlit_option_menu import option_menu
import bcrypt
import re
import time
from utils import display_logo, connect_db

# Initialize Security Session States for Brute-Force Protection
if "login_attempts" not in st.session_state:
    st.session_state["login_attempts"] = 0
if "lockout_until" not in st.session_state:
    st.session_state["lockout_until"] = 0

def check_password_strength(password):
    """Evaluates password strength and returns (score, feedback_list)."""
    score = 0
    feedback = []

    if len(password) >= 8:
        score += 1
    else:
        feedback.append("At least 8 characters")

    if re.search(r"[A-Z]", password):
        score += 1
    else:
        feedback.append("At least 1 uppercase letter (A-Z)")

    if re.search(r"[0-9]", password):
        score += 1
    else:
        feedback.append("At least 1 number (0-9)")

    if re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        score += 1
    else:
        feedback.append("At least 1 special character (!@#$%)")

    return score, feedback

def sanitize_input(text):
    """Prevents basic XSS / script injection in usernames."""
    return re.sub(r"[<>\"';]", "", text.strip())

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

def add_user(username, password):
    username = sanitize_input(username)
    if len(username) < 3:
        st.error("⚠️ Username must be at least 3 characters long.")
        return

    score, feedback = check_password_strength(password)
    if score < 3:
        st.error("⚠️ Weak Password! Please include: " + ", ".join(feedback))
        return

    conn = connect_db()
    if conn:
        create_user_table(conn)
        try:
            cur = conn.cursor()
            hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            cur.execute(
                "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                (username, hashed_password.decode('utf-8'))
            )
            conn.commit()
            cur.close()
            st.success(f"✅ Secure account created for **{username}**! Please switch to the Login tab.")
        except Exception as e:
            if "unique" in str(e).lower() or "duplicate" in str(e).lower():
                st.error("⚠️ This username is already taken. Please choose another.")
            else:
                st.error(f"Error creating account: {e}")
        finally:
            conn.close()

def authenticate_user(username, password):
    # Check Brute-Force Lockout
    current_time = time.time()
    if current_time < st.session_state["lockout_until"]:
        remaining = int(st.session_state["lockout_until"] - current_time)
        st.error(f"🔒 Too many failed attempts! Account locked for **{remaining} seconds**.")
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

            if result and bcrypt.checkpw(password.encode('utf-8'), result[0].encode('utf-8')):
                # Reset failed attempts on successful login
                st.session_state["login_attempts"] = 0
                st.session_state["authenticated"] = True
                st.session_state["logged_in"] = True
                st.session_state["username"] = username
                st.session_state["user_email"] = username
                st.session_state["last_activity"] = time.time()
                st.success(f"✅ Verified! Welcome back, **{username}**.")
                time.sleep(0.8)
                st.rerun()
            else:
                st.session_state["login_attempts"] += 1
                attempts_left = 3 - st.session_state["login_attempts"]
                if attempts_left <= 0:
                    st.session_state["lockout_until"] = time.time() + 30
                    st.session_state["login_attempts"] = 0
                    st.error("🚨 Security Alert: 3 failed login attempts. Locked for 30 seconds.")
                else:
                    # Generic message prevents User Enumeration attacks
                    st.error(f"❌ Invalid username or password. ({attempts_left} attempts remaining)")
        except Exception as e:
            st.error(f"Authentication error: {e}")
        finally:
            conn.close()

def login_page():
    display_logo()

    st.markdown(
        """
        <div style="text-align: center; margin-bottom: 10px;">
            <h2 style="margin-bottom: 0;">🔐 MediCo Security & Access Portal</h2>
            <p style="color: #64748b; font-size: 14px;">Protected with Bcrypt Hashing, Brute-Force Lockout & Session Timeout</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if 'logged_in' not in st.session_state:
        st.session_state['logged_in'] = False

    # Centered clean container
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        option = option_menu(
            menu_title=None,
            options=["Login", "Signup", "Guest Demo"],
            icons=["shield-lock", "person-plus", "person-check"],
            default_index=0,
            orientation="horizontal",
            styles={
                "container": {"padding": "4px", "background-color": "#1e293b", "border-radius": "10px"},
                "icon": {"color": "#22c55e", "font-size": "16px"},
                "nav-link": {"font-size": "15px", "text-align": "center", "margin": "0px", "color": "#e2e8f0"},
                "nav-link-selected": {"background-color": "#22c55e", "color": "white", "font-weight": "bold"},
            }
        )

        st.markdown("<br>", unsafe_allow_html=True)

        if option == "Login":
            login_form()
        elif option == "Signup":
            signup_form()
        else:
            guest_mode()

def login_form():
    with st.container(border=True):
        st.subheader("🔑 Sign In to Your Account")
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        
        if st.button("Secure Login", type="primary", use_container_width=True):
            with st.spinner("Verifying credentials..."):
                authenticate_user(username, password)

def signup_form():
    with st.container(border=True):
        st.subheader("📝 Create a Secure Account")
        username = st.text_input("Choose a Username", placeholder="Min 3 characters (letters & numbers)")
        password = st.text_input("Create Password", type="password", placeholder="Min 8 chars, 1 Upper, 1 Number, 1 Symbol")
        
        # Real-time Password Strength Meter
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

        if st.button("Register Securely", type="primary", use_container_width=True):
            if password != confirm_password:
                st.error("❌ Passwords do not match!")
            else:
                add_user(username, password)

def guest_mode():
    with st.container(border=True):
        st.subheader("👤 Evaluator / Guest Access")
        st.info("Guest mode grants temporary session access to preview the portal features.")
        if st.button("Activate Guest Session", type="primary", use_container_width=True):
            st.session_state["authenticated"] = True
            st.session_state["logged_in"] = True
            st.session_state["username"] = "Guest"
            st.session_state["user_email"] = "Guest (Limited)"
            st.session_state["last_activity"] = time.time()
            st.success("✅ Guest session activated! Redirecting...")
            time.sleep(0.6)
            st.rerun()

if __name__ == "__main__":
    login_page()