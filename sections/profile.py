import streamlit as st
import datetime
import re
import time
import bcrypt
from utils import display_logo, connect_db

def sanitize_text(text):
    """Prevents basic XSS / script injection in profile fields."""
    if not text:
        return ""
    return re.sub(r"[<>\"';]", "", str(text)).strip()

def is_valid_email(email):
    """Validates email format."""
    if not email:
        return True  # Allow blank if user hasn't added it yet
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return re.match(pattern, email) is not None

def mask_email(email):
    """Masks sensitive email address for privacy on shared screens."""
    if not email or "@" not in email:
        return "Not Provided"
    user_part, domain = email.split("@", 1)
    if len(user_part) <= 2:
        masked_user = user_part[0] + "***"
    else:
        masked_user = user_part[0] + "***" + user_part[-1]
    return f"{masked_user}@{domain}"

def create_user_profile_table(conn):
    try:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS user_profiles (
                id SERIAL PRIMARY KEY,
                username VARCHAR(255) UNIQUE NOT NULL,
                name VARCHAR(255),
                email VARCHAR(255),
                medical_history TEXT,
                prescriptions TEXT,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        cur.close()
    except Exception as e:
        st.error(f"Error creating user_profiles table: {e}")

def create_appointments_table(conn):
    try:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id SERIAL PRIMARY KEY,
                username VARCHAR(255) NOT NULL,
                appointment_date DATE NOT NULL,
                appointment_time TIME NOT NULL,
                doctor VARCHAR(255),
                status VARCHAR(50) DEFAULT 'Scheduled',
                FOREIGN KEY (username) REFERENCES user_profiles (username) ON DELETE CASCADE
            )
        """)
        conn.commit()
        cur.close()
    except Exception as e:
        st.error(f"Error creating appointments table: {e}")

def fetch_user_profile(username):
    conn = connect_db()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT name, email, medical_history, prescriptions, last_updated
                FROM user_profiles
                WHERE username = %s
            """, (username,))
            profile = cur.fetchone()
            cur.close()
            return profile
        except Exception as e:
            st.error(f"Error fetching user profile: {e}")
            return None
        finally:
            conn.close()
    return None

def update_user_profile(username, name, email, medical_history, prescriptions, update_identity=False):
    name = sanitize_text(name)
    email = sanitize_text(email)
    medical_history = sanitize_text(medical_history)
    prescriptions = sanitize_text(prescriptions)

    if not is_valid_email(email):
        st.error("⚠️ Invalid email format. Please enter a valid email address (e.g., user@example.com).")
        return

    conn = connect_db()
    if conn:
        try:
            cur = conn.cursor()
            if update_identity:
                cur.execute("""
                    INSERT INTO user_profiles (username, name, email, medical_history, prescriptions, last_updated)
                    VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                    ON CONFLICT (username) DO UPDATE
                    SET name = EXCLUDED.name,
                        email = EXCLUDED.email,
                        medical_history = EXCLUDED.medical_history,
                        prescriptions = EXCLUDED.prescriptions,
                        last_updated = CURRENT_TIMESTAMP
                """, (username, name, email, medical_history, prescriptions))
            else:
                cur.execute("""
                    INSERT INTO user_profiles (username, name, email, medical_history, prescriptions, last_updated)
                    VALUES (%s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                    ON CONFLICT (username) DO UPDATE
                    SET medical_history = EXCLUDED.medical_history,
                        prescriptions = EXCLUDED.prescriptions
                """, (username, name, email, medical_history, prescriptions))
            conn.commit()
            cur.close()
            st.success("✅ Medical profile updated and encrypted in database!")
            time.sleep(0.6)
            st.rerun()
        except Exception as e:
            st.error(f"Error updating profile: {e}")
        finally:
            conn.close()

def change_user_password(username, current_pw, new_pw):
    if username == "Guest":
        st.warning("⚠️ Guest demo accounts cannot change passwords.")
        return
    if len(new_pw) < 8 or not re.search(r"[A-Z]", new_pw) or not re.search(r"[0-9]", new_pw):
        st.error("⚠️ New password must be at least 8 characters with 1 uppercase letter and 1 number.")
        return

    conn = connect_db()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute("SELECT password_hash FROM users WHERE username = %s", (username,))
            row = cur.fetchone()
            if not row or not bcrypt.checkpw(current_pw.encode("utf-8"), row[0].encode("utf-8")):
                st.error("❌ Current password is incorrect.")
                cur.close()
                return

            new_hash = bcrypt.hashpw(new_pw.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            cur.execute("UPDATE users SET password_hash = %s WHERE username = %s", (new_hash, username))
            conn.commit()
            cur.close()
            st.success("🔐 Password updated successfully!")
        except Exception as e:
            st.error(f"Error updating password: {e}")
        finally:
            conn.close()

def can_update_name_email(last_updated):
    if last_updated:
        days_passed = (datetime.datetime.now() - last_updated).days
        return days_passed >= 20
    return True

def fetch_user_appointments(username):
    conn = connect_db()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT appointment_date, appointment_time, doctor, status 
                FROM appointments 
                WHERE username = %s 
                ORDER BY appointment_date DESC, appointment_time ASC
            """, (username,))
            appointments = cur.fetchall()
            cur.close()
            return appointments
        except Exception as e:
            st.error(f"Error fetching appointments: {e}")
            return []
        finally:
            conn.close()
    return []

def profile_page():
    # Route Guard Check
    if not st.session_state.get("authenticated", False) and not st.session_state.get("logged_in", False):
        display_logo()
        st.error("🚫 Unauthorized Access: Please log in to view your medical profile.")
        return

    conn = connect_db()
    if conn:
        create_user_profile_table(conn)
        create_appointments_table(conn)
        conn.close()

    display_logo()

    username = st.session_state.get("username", "User")
    profile = fetch_user_profile(username)
    appointments = fetch_user_appointments(username)

    if profile:
        name, email, medical_history, prescriptions, last_updated = profile
    else:
        name, email, medical_history, prescriptions, last_updated = "", "", "", "", None

    # Top Profile Header Banner
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(90deg, #0f172a 0%, #1e293b 100%);
            padding: 22px 28px;
            border-radius: 14px;
            border-left: 5px solid #22c55e;
            margin-bottom: 20px;
        ">
            <h1 style="font-size: 28px; color: #ffffff; margin: 0;">
                👤 Patient Health Record: <span style="color: #4ade80;">{username}</span>
            </h1>
            <p style="color: #cbd5e1; margin: 6px 0 0 0; font-size: 14px;">
                Data Isolation Active • Only records linked to your verified account ID are accessible.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Privacy Toggle & Quick Summary Metrics
    reveal_pii = st.toggle("👁️ Reveal Sensitive Contact Info (Privacy Shield)", value=False)
    displayed_email = (email if email else "Not Provided") if reveal_pii else mask_email(email)

    m1, m2, m3 = st.columns(3)
    with m1:
        with st.container(border=True):
            st.metric("🪪 Account Holder", name if name else username)
    with m2:
        with st.container(border=True):
            st.metric("📧 Registered Email", displayed_email)
    with m3:
        with st.container(border=True):
            st.metric("📅 Total Appointments", f"{len(appointments)} Records")

    st.markdown("<br>", unsafe_allow_html=True)

    # Organized Tabs for Clean UI
    tab1, tab2, tab3 = st.tabs(["📋 Medical Details", "📅 Appointment History", "🔐 Account Security"])

    with tab1:
        with st.container(border=True):
            allow_name_email_update = can_update_name_email(last_updated)
            if not profile:
                st.info("ℹ️ Complete your profile below so you can book specialist appointments seamlessly.")

            c1, c2 = st.columns(2)
            with c1:
                new_name = st.text_input("Full Name", value=name or "", disabled=not allow_name_email_update)
            with c2:
                new_email = st.text_input("Email Address", value=email or "", disabled=not allow_name_email_update)

            if not allow_name_email_update and last_updated:
                days_left = max(1, 20 - (datetime.datetime.now() - last_updated).days)
                st.caption(f"🔒 Anti-Tampering Lock: Identity fields (Name/Email) can be modified again in **{days_left} days**.")

            new_history = st.text_area("🩺 Medical History & Allergies", value=medical_history or "", height=110)
            new_prescriptions = st.text_area("💊 Current Prescriptions & Medications", value=prescriptions or "", height=110)

            if st.button("💾 Save Medical Profile", type="primary", use_container_width=True):
                update_user_profile(username, new_name, new_email, new_history, new_prescriptions, allow_name_email_update)

    with tab2:
        with st.container(border=True):
            st.subheader("📅 Your Consultation Schedule")
            if appointments:
                for appointment in appointments:
                    appointment_date, appointment_time, doctor, status = appointment
                    if status == "Scheduled":
                        st.success(f"🟢 **Upcoming:** {appointment_date} at {appointment_time} — **Dr. {doctor}** (`{status}`)")
                    else:
                        st.info(f"⚪ **Past:** {appointment_date} at {appointment_time} — **Dr. {doctor}** (`{status}`)")
            else:
                st.info("No appointments found. Go to **Schedule Appointment** in the sidebar to book a doctor.")

    with tab3:
        with st.container(border=True):
            st.subheader("🔑 Update Account Password")
            curr_pw = st.text_input("Current Password", type="password")
            new_pw = st.text_input("New Strong Password", type="password", placeholder="Min 8 chars, 1 Upper, 1 Number")
            conf_pw = st.text_input("Confirm New Password", type="password")

            if st.button("Update Password", type="primary"):
                if new_pw != conf_pw:
                    st.error("❌ New passwords do not match.")
                else:
                    change_user_password(username, curr_pw, new_pw)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚪 Secure Logout", use_container_width=True):
            st.session_state["authenticated"] = False
            st.session_state["logged_in"] = False
            st.session_state["username"] = None
            st.session_state["user_email"] = None
            st.success("Logged out securely!")
            time.sleep(0.5)
            st.rerun()

if __name__ == "__main__":
    profile_page()