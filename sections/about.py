import streamlit as st


def about_page():
    st.markdown(
        """
        <style>
        .hero-saas {
            background: radial-gradient(circle at top right, rgba(16, 185, 129, 0.22), transparent 45%),
                        linear-gradient(135deg, #0f172a 0%, #1e293b 65%, #064e3b 100%);
            padding: 36px 34px;
            border-radius: 20px;
            border: 1px solid rgba(52, 211, 153, 0.25);
            color: #ffffff;
            margin-bottom: 22px;
            box-shadow: 0 18px 38px rgba(15, 23, 42, 0.14);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }
        .hero-saas:hover {
            transform: translateY(-3px);
            box-shadow: 0 22px 44px rgba(16, 185, 129, 0.22);
        }
        .hero-badge {
            display: inline-block;
            background: rgba(16, 185, 129, 0.18);
            border: 1px solid rgba(52, 211, 153, 0.35);
            color: #6ee7b7;
            padding: 5px 14px;
            border-radius: 999px;
            font-size: 11.5px;
            font-weight: 700;
            letter-spacing: 0.5px;
        }

        .kpi-card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 16px;
            padding: 18px 20px;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
            transition: all 0.25s ease;
            height: 100%;
        }
        .kpi-card:hover {
            transform: translateY(-4px);
            border-color: #10b981;
            box-shadow: 0 12px 24px rgba(16, 185, 129, 0.15);
        }
        .kpi-label {
            color: #64748b;
            font-size: 12px;
            font-weight: 600;
            margin-bottom: 6px;
            text-transform: uppercase;
            letter-spacing: 0.4px;
        }
        .kpi-value {
            color: #0f172a;
            font-size: 21px;
            font-weight: 800;
            margin-bottom: 8px;
        }
        .kpi-pill {
            display: inline-block;
            background: #ecfdf5;
            color: #059669;
            font-size: 11.5px;
            font-weight: 700;
            padding: 3px 10px;
            border-radius: 999px;
        }

        .module-card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 16px;
            padding: 24px 22px;
            box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
            transition: all 0.28s ease;
            height: 100%;
        }
        .module-card:hover {
            transform: translateY(-5px);
            border-color: #10b981;
            box-shadow: 0 16px 30px rgba(16, 185, 129, 0.16);
        }
        .module-icon {
            width: 44px;
            height: 44px;
            border-radius: 12px;
            background: #ecfdf5;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 22px;
            margin-bottom: 14px;
            border: 1px solid #a7f3d0;
        }
        .module-title {
            color: #0f172a;
            font-size: 18px;
            font-weight: 700;
            margin: 0 0 8px 0;
        }
        .module-desc {
            color: #475569;
            font-size: 14px;
            line-height: 1.6;
            margin: 0 0 14px 0;
        }
        .module-tag {
            color: #059669;
            font-size: 12px;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # 1. Hero Banner
    st.markdown(
        """
        <div class="hero-saas">
            <div class="hero-badge">✦ AI-POWERED HEALTHCARE PLATFORM</div>
            <h1 style="color: #ffffff; margin: 14px 0 10px 0; font-size: 33px; font-weight: 800; letter-spacing: -0.5px;">
                Smart Medical Diagnostics & Care, Built for Web & Mobile
            </h1>
            <p style="color: #cbd5e1; font-size: 15.5px; line-height: 1.65; max-width: 820px; margin: 0;">
                Chat with our <b>MediCo AI Assistant</b> (5 free consultations without login), analyze lab reports and medical scans,
                manage your personal health profile, and book doctor appointments online—all in one place.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Quick Action Buttons
    cta1, cta2, _ = st.columns([1.4, 1.5, 2.1])
    with cta1:
        if st.button("🔵 Continue with Google (Gmail)", type="primary", use_container_width=True):
            st.session_state["redirect_to_login"] = True
            st.session_state["auth_tab_hint"] = "gmail"
            st.rerun()
    with cta2:
        st.markdown(
            """
            <div style="background:#ffffff; border:1px solid #cbd5e1; border-radius:10px; padding:9px 14px;
                        text-align:center; font-size:13.5px; font-weight:600; color:#0f172a;">
                💬 Open <b>AI Assistant</b> for 5 Free Chats
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)

    # 2. Clean 4-Card Summary
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            """
            <div class="kpi-card">
                <div class="kpi-label">AI Medical Chat</div>
                <div class="kpi-value">Gemini AI</div>
                <span class="kpi-pill">✓ 5 Free Chats + Report Scan</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            """
            <div class="kpi-card">
                <div class="kpi-label">Quick Sign-In</div>
                <div class="kpi-value">Gmail + Password</div>
                <span class="kpi-pill">✓ Encrypted Login</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            """
            <div class="kpi-card">
                <div class="kpi-label">Doctor Appointments</div>
                <div class="kpi-value">Instant Booking</div>
                <span class="kpi-pill">✓ Choose Specialist & Slot</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            """
            <div class="kpi-card">
                <div class="kpi-label">Availability</div>
                <div class="kpi-value">24/7 Access</div>
                <span class="kpi-pill">✓ Web & Mobile Ready</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 24px;'></div>", unsafe_allow_html=True)

    # 3. Core Features (3 Clear Cards)
    st.markdown(
        "<h3 style='color:#0f172a; font-weight:800; margin-bottom:14px;'>What You Can Do on MediCo</h3>",
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown(
            """
            <div class="module-card">
                <div class="module-icon">🤖</div>
                <div class="module-title">AI Medical Assistant</div>
                <div class="module-desc">
                    Ask health questions in a ChatGPT-style chat or upload X-rays and blood reports for instant,
                    easy-to-understand summaries. Get 5 free chats before logging in.
                </div>
                <div class="module-tag">✓ Symptom Guidance & Report Analysis</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            """
            <div class="module-card">
                <div class="module-icon">👤</div>
                <div class="module-title">Personal Health Profile</div>
                <div class="module-desc">
                    Keep your blood group, allergies, medical history, and emergency contact details safely saved
                    in your private account for quick access anytime.
                </div>
                <div class="module-tag">✓ Private & Secure Patient Records</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c3:
        st.markdown(
            """
            <div class="module-card">
                <div class="module-icon">📅</div>
                <div class="module-title">Book Doctor Appointments</div>
                <div class="module-desc">
                    Select a specialist doctor, pick an available date and time slot without double-booking,
                    and download your appointment confirmation slip right away.
                </div>
                <div class="module-tag">✓ Easy Online Scheduling & Receipt</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


if __name__ == "__main__":
    about_page()