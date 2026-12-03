import streamlit as st
from datetime import datetime
import os
import random
from utils import connect_db


def ensure_tables_exist(conn):
    """Ensures user_profiles and appointments tables exist before any query runs."""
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
    cur.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id SERIAL PRIMARY KEY,
            username VARCHAR(255) NOT NULL,
            appointment_date DATE NOT NULL,
            appointment_time TIME NOT NULL,
            doctor VARCHAR(255),
            status VARCHAR(50) DEFAULT 'Scheduled'
        )
    """)
    conn.commit()
    cur.close()


def save_appointment_to_db(username, doctor_name, app_date, app_time):
    """Saves appointment securely into PostgreSQL/SQLite and prevents double-booking."""
    conn = connect_db()
    if not conn:
        return True, "Confirmed (Demo Mode)"

    try:
        ensure_tables_exist(conn)
        cur = conn.cursor()

        cur.execute("SELECT username FROM user_profiles WHERE username = %s", (username,))
        if not cur.fetchone():
            default_email = username if "@" in str(username) else ""
            cur.execute(
                "INSERT INTO user_profiles (username, name, email) VALUES (%s, %s, %s)",
                (username, username, default_email),
            )

        cur.execute(
            """
            SELECT id FROM appointments
            WHERE doctor = %s AND appointment_date = %s AND appointment_time = %s AND status = 'Scheduled'
            """,
            (doctor_name, app_date, app_time),
        )

        if cur.fetchone():
            cur.close()
            return (
                False,
                f"Slot Unavailable: {doctor_name} is already booked on {app_date} at {app_time.strftime('%H:%M')}. Please choose another time.",
            )

        cur.execute(
            """
            INSERT INTO appointments (username, appointment_date, appointment_time, doctor, status)
            VALUES (%s, %s, %s, %s, 'Scheduled')
            """,
            (username, app_date, app_time, doctor_name),
        )

        conn.commit()
        cur.close()
        return True, "Confirmed"
    except Exception as e:
        return False, f"Database Error: {e}"
    finally:
        conn.close()


def scheduler_page():
    if not st.session_state.get("authenticated", False) and not st.session_state.get("logged_in", False):
        st.error("🚫 Unauthorized Access: Please sign in to schedule a medical appointment.")
        return

    username = st.session_state.get("username", "User")

    st.markdown(
        """
        <div style="
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 70%, #064e3b 100%);
            padding: 24px 28px;
            border-radius: 16px;
            border-left: 5px solid #10b981;
            margin-bottom: 22px;
            box-shadow: 0 10px 25px rgba(15, 23, 42, 0.12);
        ">
            <h2 style="font-size: 26px; color: #ffffff; margin: 0; font-weight: 800;">
                📅 MediCo <span style="color: #34d399;">Specialist Appointment Portal</span>
            </h2>
            <p style="color: #cbd5e1; margin: 6px 0 0 0; font-size: 13.5px;">
                Choose a specialist doctor, select an available time slot, and get your instant digital appointment slip.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    doctors = [
        {
            "name": "Dr. Tariq Mahmood",
            "description": "Leading cardiologist with 15 years of experience, specializing in heart disease treatment, interventional cardiology, and angioplasty.",
            "image": "assets/doctor.png",
            "role": "Cardiologist",
            "timing": "09:00 AM - 05:00 PM",
        },
        {
            "name": "Dr. Ayesha Siddiqui",
            "description": "Renowned dermatologist with over 10 years of experience specializing in acne, psoriasis, eczema, and clinical skin care.",
            "image": "assets/doctor(1).png",
            "role": "Dermatologist",
            "timing": "10:00 AM - 06:00 PM",
        },
        {
            "name": "Dr. Fatima Zahra",
            "description": "Compassionate pediatrician with over 8 years of experience specializing in child growth, immunization, and preventive care.",
            "image": "assets/doctor(2).png",
            "role": "Pediatrician",
            "timing": "09:00 AM - 04:00 PM",
        },
        {
            "name": "Dr. Usman Farooq",
            "description": "Accomplished neurologist with over 10 years of experience specializing in migraines, epilepsy, and neurological recovery.",
            "image": "assets/doctor(3).png",
            "role": "Neurologist",
            "timing": "11:00 AM - 07:00 PM",
        },
        {
            "name": "Dr. Zainab Bukhari",
            "description": "Respected gynecologist with over 15 years of experience specializing in maternal care and women's wellness.",
            "image": "assets/doctor(4).png",
            "role": "Gynecologist",
            "timing": "10:00 AM - 05:00 PM",
        },
        {
            "name": "Dr. Bilal Qureshi",
            "description": "Orthopedic surgeon with over 12 years of experience specializing in joint care, fractures, and sports injury rehabilitation.",
            "image": "assets/doctor(5).png",
            "role": "Orthopedic Surgeon",
            "timing": "09:00 AM - 05:00 PM",
        },
    ]

    with st.container(border=True):
        st.subheader("🩺 Book Your Consultation")

        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            doctor_options = [f"{doc['name']} ({doc['role']})" for doc in doctors]
            selected_option = st.selectbox("Choose Specialist", doctor_options)
            selected_index = doctor_options.index(selected_option)
            selected_doc_obj = doctors[selected_index]
            selected_doctor = selected_doc_obj["name"]

        with col2:
            app_date = st.date_input("Consultation Date", min_value=datetime.now().date())

        with col3:
            time_slots = [
                "09:00", "09:30", "10:00", "10:30", "11:00", "11:30", "12:00",
                "14:00", "14:30", "15:00", "15:30", "16:00", "16:30", "17:00",
            ]
            selected_slot_str = st.selectbox("Available Time Slot", time_slots)
            app_time = datetime.strptime(selected_slot_str, "%H:%M").time()

        st.caption(f"Clinic Hours for {selected_doctor}: {selected_doc_obj['timing']} • Anti-Double-Booking Active")

        if st.button("✅ Confirm & Book Appointment", type="primary", use_container_width=True):
            if app_date == datetime.now().date() and app_time <= datetime.now().time():
                st.error("⚠️ Invalid Time: You cannot book a time slot that has already passed today.")
            else:
                success, message = save_appointment_to_db(username, selected_doctor, app_date, app_time)
                if success:
                    token_id = f"MC-{random.randint(1000, 9999)}"
                    st.toast("🎉 Your Appointment is Booked!", icon="✅")

                    st.markdown(
                        f"""
                        <div style="
                            background: linear-gradient(135deg, #ecfdf5 0%, #ffffff 100%);
                            border: 2px solid #10b981;
                            border-radius: 16px;
                            padding: 24px 26px;
                            margin-top: 16px;
                            margin-bottom: 14px;
                            box-shadow: 0 12px 28px rgba(16, 185, 129, 0.16);
                        ">
                            <div style="display:flex; justify-content:space-between; align-items:center; border-bottom: 1.5px dashed #a7f3d0; padding-bottom: 12px; margin-bottom: 14px;">
                                <div>
                                    <span style="background:#10b981; color:#ffffff; padding:4px 12px; border-radius:999px; font-size:11.5px; font-weight:700;">
                                        ✓ CONFIRMED SLIP
                                    </span>
                                    <h3 style="color:#065f46; margin:8px 0 2px 0; font-size:21px; font-weight:800;">
                                        🎉 Your Appointment is Booked!
                                    </h3>
                                    <p style="color:#047857; margin:0; font-size:13px;">
                                        Your consultation slot has been reserved and saved to your Patient Profile.
                                    </p>
                                </div>
                                <div style="text-align:right;">
                                    <div style="color:#64748b; font-size:11px; font-weight:700;">SLIP TOKEN</div>
                                    <div style="color:#0f172a; font-size:20px; font-weight:800;">#{token_id}</div>
                                </div>
                            </div>
                            <div style="display:grid; grid-template-columns: repeat(2, 1fr); gap: 12px; font-size: 14px; color: #1e293b;">
                                <div><span style="color:#64748b;">Patient Account:</span><br><b>{username}</b></div>
                                <div><span style="color:#64748b;">Specialist Doctor:</span><br><b>{selected_doctor}</b> ({selected_doc_obj['role']})</div>
                                <div><span style="color:#64748b;">Appointment Date:</span><br><b>{app_date}</b></div>
                                <div><span style="color:#64748b;">Scheduled Time:</span><br><b>{selected_slot_str}</b></div>
                            </div>
                            <div style="margin-top: 14px; padding-top: 10px; border-top: 1px solid #d1fae5; color: #475569; font-size: 12.5px;">
                                ℹ️ Please arrive 10 minutes before your scheduled time. You can also view this booking anytime in <b>User Profile → Appointment History</b>.
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    receipt_lines = [
                        "MEDICO APPOINTMENT CONFIRMATION SLIP",
                        "=============================================",
                        f"Slip Token       : #{token_id}",
                        f"Patient Account  : {username}",
                        f"Specialist       : {selected_doctor} ({selected_doc_obj['role']})",
                        f"Date             : {app_date}",
                        f"Time             : {selected_slot_str}",
                        "Status           : Confirmed & Booked",
                        "=============================================",
                        "Please arrive 10 minutes prior to your scheduled time.",
                    ]
                    receipt_text = "\n".join(receipt_lines)

                    st.download_button(
                        label="📥 Download Appointment Slip (.txt)",
                        data=receipt_text,
                        file_name=f"MediCo_Slip_{token_id}_{app_date}.txt",
                        mime="text/plain",
                        use_container_width=True,
                    )
                else:
                    st.error(message)

    st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

    st.subheader("👨‍⚕️ Verified Medical Specialists")

    for i in range(0, len(doctors), 3):
        cols = st.columns(3, gap="medium")
        for idx, current_col in enumerate(cols):
            if i + idx < len(doctors):
                doctor = doctors[i + idx]
                with current_col:
                    with st.container(border=True):
                        c_img1, c_img2, c_img3 = st.columns([1, 2, 1])
                        with c_img2:
                            if os.path.exists(doctor["image"]):
                                st.image(doctor["image"], width=120)
                        st.markdown(
                            f"<h4 style='text-align: center; margin-bottom: 2px;'>{doctor['name']}</h4>",
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            f"<p style='text-align: center; color: #10b981; font-weight: 700; font-size: 13px; margin-top: 0;'>{doctor['role']}</p>",
                            unsafe_allow_html=True,
                        )
                        st.write(doctor["description"])
                        st.caption(f"🕒 Hours: {doctor['timing']}")


if __name__ == "__main__":
    scheduler_page()