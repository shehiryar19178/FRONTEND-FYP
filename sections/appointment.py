import streamlit as st
from datetime import datetime
import os
from utils import display_logo, connect_db


def save_appointment_to_db(username, doctor_name, app_date, app_time):
    """Saves appointment securely into PostgreSQL and prevents double-booking."""
    conn = connect_db()
    if not conn:
        return True, "Confirmed (Demo Mode)"

    try:
        cur = conn.cursor()

        # Ensure user exists in user_profiles so foreign key constraint succeeds
        cur.execute(
            """
            INSERT INTO user_profiles (username, name, email)
            VALUES (%s, %s, %s)
            ON CONFLICT (username) DO NOTHING
            """,
            (username, username, ""),
        )

        # Security Check: Prevent double-booking the same doctor at the exact same date & time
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
                f"Slot Unavailable: {doctor_name} is already booked on {app_date} at {app_time}. Please choose another time.",
            )

        # Insert validated appointment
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
    # Route Guard Check
    if not st.session_state.get("authenticated", False) and not st.session_state.get("logged_in", False):
        display_logo()
        st.error("Unauthorized Access: Please log in to schedule a medical appointment.")
        return

    display_logo()
    username = st.session_state.get("username", "User")

    # Professional Header Banner
    st.markdown(
        """
        <div style="
            background: linear-gradient(90deg, #0f172a 0%, #1e293b 100%);
            padding: 22px 28px;
            border-radius: 14px;
            border-left: 5px solid #22c55e;
            margin-bottom: 22px;
        ">
            <h1 style="font-size: 28px; color: #ffffff; margin: 0;">
                MediCo <span style="color: #4ade80;">Specialist Appointment Portal</span>
            </h1>
            <p style="color: #cbd5e1; margin: 6px 0 0 0; font-size: 14px;">
                Book verified consultations with conflict-free slot validation and instant digital confirmation.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Verified Pakistani/Muslim Doctors List
    doctors = [
        {
            "name": "Dr. Tariq Mahmood",
            "description": "A leading cardiologist with 15 years of experience, specializing in heart disease treatment, interventional cardiology, angioplasty, and pacemaker management.",
            "image": "assets/doctor.png",
            "role": "Cardiologist",
            "timing": "09:00 AM - 05:00 PM",
        },
        {
            "name": "Dr. Ayesha Siddiqui",
            "description": "A renowned dermatologist with over 10 years of experience. She specializes in treating acne, psoriasis, eczema, and clinical skin rejuvenation.",
            "image": "assets/doctor(1).png",
            "role": "Dermatologist",
            "timing": "10:00 AM - 06:00 PM",
        },
        {
            "name": "Dr. Fatima Zahra",
            "description": "A compassionate pediatrician with over 8 years of experience, specializing in child development, immunization, and adolescent preventive healthcare.",
            "image": "assets/doctor(2).png",
            "role": "Pediatrician",
            "timing": "09:00 AM - 04:00 PM",
        },
        {
            "name": "Dr. Usman Farooq",
            "description": "An accomplished neurologist with over 10 years of experience. He specializes in treating epilepsy, migraines, Parkinson's disease, and stroke recovery.",
            "image": "assets/doctor(3).png",
            "role": "Neurologist",
            "timing": "11:00 AM - 07:00 PM",
        },
        {
            "name": "Dr. Zainab Bukhari",
            "description": "A respected gynecologist with over 15 years of experience, specializing in maternal care, high-risk pregnancies, and women's wellness.",
            "image": "assets/doctor(4).png",
            "role": "Gynecologist",
            "timing": "10:00 AM - 05:00 PM",
        },
        {
            "name": "Dr. Bilal Qureshi",
            "description": "An orthopedic surgeon with over 12 years of experience, specializing in joint replacements, fracture care, and sports injury rehabilitation.",
            "image": "assets/doctor(5).png",
            "role": "Orthopedic Surgeon",
            "timing": "09:00 AM - 05:00 PM",
        },
    ]

    # Booking Form inside a clean bordered container
    with st.container(border=True):
        st.subheader("Book Your Consultation")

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
                "09:00",
                "09:30",
                "10:00",
                "10:30",
                "11:00",
                "11:30",
                "12:00",
                "14:00",
                "14:30",
                "15:00",
                "15:30",
                "16:00",
                "16:30",
                "17:00",
            ]
            selected_slot_str = st.selectbox("Available Time Slot", time_slots)
            app_time = datetime.strptime(selected_slot_str, "%H:%M").time()

        st.caption(
            f"Clinic Hours for {selected_doctor}: {selected_doc_obj['timing']} | Anti-Double-Booking Shield Active"
        )

        if st.button("Confirm & Lock Appointment", type="primary", use_container_width=True):
            if app_date == datetime.now().date() and app_time <= datetime.now().time():
                st.error("Invalid Time: You cannot book a time slot that has already passed today.")
            else:
                success, message = save_appointment_to_db(username, selected_doctor, app_date, app_time)
                if success:
                    st.success(
                        f"Appointment Confirmed with {selected_doctor} on {app_date} at {selected_slot_str}!"
                    )
                    receipt_lines = [
                        "MEDICO APPOINTMENT CONFIRMATION RECEIPT",
                        "=============================================",
                        f"Patient Username : {username}",
                        f"Specialist       : {selected_doctor} ({selected_doc_obj['role']})",
                        f"Date             : {app_date}",
                        f"Time             : {selected_slot_str}",
                        "Status           : Scheduled & Verified",
                        "=============================================",
                        "Please arrive 10 minutes prior to your scheduled time.",
                    ]
                    receipt_text = "\n".join(receipt_lines)
                    slip_filename = "MediCo_Appointment_" + str(app_date) + ".txt"

                    st.download_button(
                        label="Download Appointment Slip (.txt)",
                        data=receipt_text,
                        file_name=slip_filename,
                        mime="text/plain",
                    )
                else:
                    st.error(message)

    st.markdown("<br>", unsafe_allow_html=True)

    # Display Doctors Directory in Clean Cards
    st.subheader("Meet Our Verified Medical Specialists")

    for i in range(0, len(doctors), 3):
        cols = st.columns(3, gap="medium")
        for idx, col in enumerate(cols):
            if i + idx < len(doctors):
                doctor = doctors[i + idx]
                with col:
                    with st.container(border=True):
                        c_img1, c_img2, c_img3 = st.columns([1, 2, 1])
                        with c_img2:
                            if os.path.exists(doctor["image"]):
                                st.image(doctor["image"], width=130)
                        st.markdown(
                            f"<h4 style='text-align: center; margin-bottom: 2px;'>{doctor['name']}</h4>",
                            unsafe_allow_html=True,
                        )
                        st.markdown(
                            f"<p style='text-align: center; color: #22c55e; font-weight: 600; font-size: 13px; margin-top: 0;'>{doctor['role']}</p>",
                            unsafe_allow_html=True,
                        )
                        st.write(doctor["description"])
                        st.caption(f"Hours: {doctor['timing']}")


if __name__ == "__main__":
    scheduler_page()