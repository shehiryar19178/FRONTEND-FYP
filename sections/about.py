import streamlit as st
from utils import display_logo


def about_page():
    # Display centered logo
    display_logo()

    # Interactive Hover Effect for Hero Banner & All Cards
    st.markdown(
        """
        <style>
        .hero-banner {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 60%, #14532d 100%);
            padding: 35px 30px;
            border-radius: 16px;
            border-left: 6px solid #22c55e;
            color: white;
            margin-bottom: 25px;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.15);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        .hero-banner:hover {
            transform: translateY(-4px);
            box-shadow: 0 16px 32px rgba(34, 197, 94, 0.28);
        }

        /* Smooth hover lift & green border glow on all bordered cards */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease !important;
            border-radius: 14px !important;
        }
        div[data-testid="stVerticalBlockBorderWrapper"]:hover {
            transform: translateY(-6px) !important;
            box-shadow: 0 12px 24px rgba(34, 197, 94, 0.22) !important;
            border-color: #22c55e !important;
            cursor: pointer;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # 1. Hero Banner Section
    st.markdown(
        """
        <div class="hero-banner">
            <span style="
                background-color: rgba(34, 197, 94, 0.2);
                color: #4ade80;
                padding: 5px 12px;
                border-radius: 20px;
                font-size: 12px;
                font-weight: 600;
                letter-spacing: 0.5px;
            ">AI-POWERED & HIPAA-INSPIRED SECURE PORTAL</span>
            <h1 style="color: #ffffff; margin-top: 12px; margin-bottom: 10px; font-size: 32px;">
                Welcome to MediCo Healthcare System
            </h1>
            <p style="color: #cbd5e1; font-size: 16px; line-height: 1.6; max-width: 850px; margin-bottom: 0;">
                MediCo bridges the gap between intelligent medical diagnostics and enterprise-grade data security. 
                Analyze medical reports with Generative AI, manage encrypted patient records, and book verified specialist appointments—all in one unified platform.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 2. Key Platform Metrics (4 Columns)
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        with st.container(border=True):
            st.metric(label="AI Diagnostic Engine", value="Gemini Vision", delta="Instant Report Analysis")
    with m2:
        with st.container(border=True):
            st.metric(label="Password Security", value="Bcrypt Salted", delta="Brute-Force Protected")
    with m3:
        with st.container(border=True):
            st.metric(label="Specialist Network", value="24/7 Booking", delta="Conflict-Free Slots")
    with m4:
        with st.container(border=True):
            st.metric(label="Session Protection", value="15-Min Auto Lock", delta="Route Guard Active")

    st.markdown("<br>", unsafe_allow_html=True)

    # 3. Core Modules Section (3 Feature Cards)
    st.subheader("Core Healthcare Modules")
    c1, c2, c3 = st.columns(3)

    with c1:
        with st.container(border=True):
            st.markdown("### AI Medical Assistant")
            st.write(
                "Upload X-rays, lab reports, or prescriptions for instant AI-driven clinical summaries, "
                "symptom insights, and structured health recommendations."
            )
            st.caption("Strict Image Validation • Prompt Sanitization")

    with c2:
        with st.container(border=True):
            st.markdown("### Secure User Profile")
            st.write(
                "Maintain your personal medical history, track past diagnostic results, and manage emergency "
                "health records with strict user-level data isolation."
            )
            st.caption("Privacy Data Masking • Authenticated Access Only")

    with c3:
        with st.container(border=True):
            st.markdown("### Smart Appointments")
            st.write(
                "Browse verified medical specialists, select conflict-free consultation slots, and generate "
                "instant appointment confirmation receipts."
            )
            st.caption("Double-Booking Prevention • Date Validation")

    st.markdown("<br>", unsafe_allow_html=True)

    # 4. Security Architecture Highlight (For FYP Evaluation)
    with st.expander("View MediCo Security & Frontend Architecture", expanded=True):
        s1, s2 = st.columns(2)
        with s1:
            st.markdown(
                """
                **Authentication & Access Control:**
                - **Bcrypt Cryptographic Hashing:** Zero plaintext passwords stored in PostgreSQL.
                - **Route Guard Middleware:** Unauthorized users cannot bypass login to view medical modules.
                - **Brute-Force Lockout:** Automatic 30-second lock after 3 failed login attempts.
                """
            )
        with s2:
            st.markdown(
                """
                **Data & Input Defense:**
                - **SQL Injection Prevention:** 100% parameterized database queries.
                - **XSS & Input Sanitization:** Regex filtering on all user-submitted form fields.
                - **Idle Session Timeout:** Auto-logout after 15 minutes of inactivity to protect shared terminals.
                """
            )

    st.info("Getting Started: Select **Login** from the left sidebar to sign in, register a new account, or activate **Guest Demo** mode.")


if __name__ == "__main__":
    about_page()