import streamlit as st
import os
import re
import time
from datetime import datetime
from PIL import Image
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("API_KEY")
if api_key:
    genai.configure(api_key=api_key)

# Constants
MAX_INPUT_LENGTH = 1200
MAX_FILE_SIZE_MB = 5
ALLOWED_IMAGE_TYPES = ["png", "jpg", "jpeg"]
COOLDOWN_SECONDS = 3
FREE_GUEST_CHAT_LIMIT = 5


def sanitize_prompt(text):
    cleaned = re.sub(r"<[^>]*>", "", text)
    return cleaned.strip()


def validate_uploaded_image(uploaded_file):
    if uploaded_file is None:
        return True, None
    file_size_mb = uploaded_file.size / (1024 * 1024)
    if file_size_mb > MAX_FILE_SIZE_MB:
        return False, f"File size ({file_size_mb:.2f} MB) exceeds the {MAX_FILE_SIZE_MB} MB limit."
    try:
        img = Image.open(uploaded_file)
        img.verify()
        uploaded_file.seek(0)
        return True, Image.open(uploaded_file)
    except Exception:
        return False, "Invalid or corrupted image file."


def analyze_with_gemini(chat_history, current_prompt, image_obj=None):
    try:
        system_prompt = (
            "You are MediCo AI, an empathetic, highly intelligent clinical assistant similar to ChatGPT for healthcare. "
            "Respond conversationally yet clearly with structured bullet points when helpful: "
            "1) Key Clinical Observations, 2) Practical Precautions & Care, 3) Red Flags (When to see a doctor). "
            "Keep answers concise, accurate, and easy to understand."
        )

        model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            generation_config={"temperature": 0.65, "max_output_tokens": 2048},
            system_instruction=system_prompt,
        )

        # Build recent context from conversation history (last 6 messages)
        context_lines = []
        for msg in chat_history[-6:]:
            role_label = "Patient" if msg["role"] == "user" else "MediCo AI"
            context_lines.append(f"{role_label}: {msg['content']}")
        context_block = "\n".join(context_lines)

        full_prompt = (
            f"Previous conversation context:\n{context_block}\n\nCurrent Patient Query: {current_prompt}"
            if context_block
            else current_prompt
        )

        payload = [full_prompt]
        if image_obj is not None:
            payload.append(image_obj)

        response = model.generate_content(payload)
        return response.text
    except Exception as e:
        return f"⚠️ AI Engine Error: {e}"


def render_gmail_paywall_gate():
    """Displays a sleek ChatGPT-style authentication gate after 5 free guest messages."""
    st.markdown(
        """
        <div style="
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            border: 1.5px solid #10b981;
            border-radius: 18px;
            padding: 32px 28px;
            text-align: center;
            margin: 22px 0;
            box-shadow: 0 20px 40px rgba(15, 23, 42, 0.18);
        ">
            <div style="display:inline-block; background: rgba(16,185,129,0.18); color:#34d399;
                        padding: 5px 14px; border-radius: 999px; font-size: 12px; font-weight: 700; margin-bottom: 12px;">
                FREE CONSULTATION LIMIT REACHED (5 / 5 USED)
            </div>
            <h2 style="color: #ffffff; margin: 0 0 10px 0; font-size: 26px;">
                Continue Your Medical Consultation with Gmail
            </h2>
            <p style="color: #cbd5e1; max-width: 560px; margin: 0 auto 20px auto; font-size: 14.5px; line-height: 1.6;">
                You've used your <b>5 free guest messages</b>. Sign in with your <b>Google (Gmail)</b> account or MediCo ID
                to unlock <b>unlimited AI diagnostics</b>, medical scan uploads, and encrypted history.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_sp1, col_btn1, col_btn2, col_sp2 = st.columns([1, 1.5, 1.5, 1])
    with col_btn1:
        if st.button("🔵 Continue with Google (Gmail)", type="primary", use_container_width=True):
            st.session_state["redirect_to_login"] = True
            st.session_state["auth_tab_hint"] = "gmail"
            st.rerun()
    with col_btn2:
        if st.button("🔐 Sign In / Create Free Account", use_container_width=True):
            st.session_state["redirect_to_login"] = True
            st.session_state["auth_tab_hint"] = "login"
            st.rerun()


def ai_analysis_view():
    is_logged_in = st.session_state.get("authenticated", False)

    if "ai_messages" not in st.session_state:
        st.session_state["ai_messages"] = []
    if "guest_chat_count" not in st.session_state:
        st.session_state["guest_chat_count"] = 0
    if "last_ai_request" not in st.session_state:
        st.session_state["last_ai_request"] = 0

    # Top Chat Header Bar
    hdr_col1, hdr_col2 = st.columns([3.5, 1])
    with hdr_col1:
        st.markdown(
            """
            <h2 style="margin: 0; color: #0f172a; font-weight: 800; font-size: 26px;">
                🤖 MediCo <span style="color: #10b981;">Clinical AI Assistant</span>
            </h2>
            <p style="margin: 2px 0 12px 0; color: #64748b; font-size: 13.5px;">
                Ask health questions, interpret lab reports, or analyze medical scans in real time.
            </p>
            """,
            unsafe_allow_html=True,
        )
    with hdr_col2:
        if st.button("🗑️ New Chat", use_container_width=True):
            st.session_state["ai_messages"] = []
            st.rerun()

    # Optional Medical Image Attachment Expander (Clean ChatGPT-style)
    with st.expander("📎 Attach Medical Scan / Lab Report (PNG, JPG — Max 5MB)", expanded=False):
        uploaded_file = st.file_uploader(
            "Upload report or X-ray image",
            type=ALLOWED_IMAGE_TYPES,
            label_visibility="collapsed",
            key="chat_medical_upload",
        )
        valid_img, image_obj_or_err = validate_uploaded_image(uploaded_file)
        if not valid_img:
            st.error(image_obj_or_err)
            image_obj_or_err = None
        elif image_obj_or_err is not None:
            st.image(image_obj_or_err, caption="Attached Medical Image Ready", width=220)

    # Empty State: ChatGPT-style Starter Prompt Cards
    starter_prompt = None
    if len(st.session_state["ai_messages"]) == 0:
        st.markdown(
            """
            <div style="text-align:center; padding: 28px 16px 18px 16px;">
                <div style="font-size: 40px; margin-bottom: 8px;">🩺</div>
                <h3 style="color: #0f172a; margin: 0 0 6px 0; font-weight: 700;">How can I help with your health today?</h3>
                <p style="color: #64748b; font-size: 14px; margin: 0;">Choose a quick clinical prompt below or type your symptoms in the chat bar.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        c1, c2, c3 = st.columns(3)
        with c1:
            if st.button("🤒 Fever, sore throat & body ache care", use_container_width=True):
                starter_prompt = "I have a mild fever, sore throat, and body aches since yesterday. What home care and precautions should I follow?"
        with c2:
            if st.button("🧪 How to read CBC blood test results?", use_container_width=True):
                starter_prompt = "Can you explain what key markers like WBC, Hemoglobin, and Platelets mean in a CBC blood report?"
        with c3:
            if st.button("💊 Tips for healthy blood pressure & heart", use_container_width=True):
                starter_prompt = "What daily lifestyle and diet habits help maintain healthy blood pressure naturally?"

    # Render Chat History
    for idx, message in enumerate(st.session_state["ai_messages"]):
        avatar = "🧑‍⚕️" if message["role"] == "user" else "🤖"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])
            if message["role"] == "assistant" and idx == len(st.session_state["ai_messages"]) - 1:
                report_txt = (
                    f"MEDICO CLINICAL AI SUMMARY\nDate: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
                    f"{'-'*45}\n{message['content']}\n\nDisclaimer: Informational purposes only."
                )
                st.download_button(
                    label="📥 Export Summary (.txt)",
                    data=report_txt,
                    file_name=f"MediCo_Summary_{datetime.now().strftime('%H%M%S')}.txt",
                    mime="text/plain",
                    key=f"dl_msg_{idx}",
                )

    # Check 5-Message Free Limit for Unauthenticated Guests
    guest_limit_reached = (not is_logged_in) and (st.session_state["guest_chat_count"] >= FREE_GUEST_CHAT_LIMIT)

    if guest_limit_reached:
        render_gmail_paywall_gate()
        return

    # ChatGPT-Style Bottom Input Bar
    remaining_msg = (
        "Unlimited Messages (Verified Account)"
        if is_logged_in
        else f"{FREE_GUEST_CHAT_LIMIT - st.session_state['guest_chat_count']} free messages remaining before Gmail sign-in"
    )
    user_prompt = st.chat_input(f"Message MediCo AI... ({remaining_msg})", max_chars=MAX_INPUT_LENGTH)
    active_query = starter_prompt if starter_prompt else user_prompt

    if active_query:
        elapsed = time.time() - st.session_state["last_ai_request"]
        if elapsed < COOLDOWN_SECONDS:
            st.toast(f"⏳ Please wait {int(COOLDOWN_SECONDS - elapsed) + 1}s before sending next message.")
            return

        clean_query = sanitize_prompt(active_query)
        if not clean_query:
            return

        if not api_key:
            st.error("🔑 Gemini `API_KEY` not found in `.env` file.")
            return

        # Append User Message & Increment Guest Counter
        st.session_state["ai_messages"].append({"role": "user", "content": clean_query})
        if not is_logged_in:
            st.session_state["guest_chat_count"] += 1

        with st.chat_message("user", avatar="🧑‍⚕️"):
            st.markdown(clean_query)

        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("MediCo AI is analyzing..."):
                st.session_state["last_ai_request"] = time.time()
                ai_reply = analyze_with_gemini(
                    st.session_state["ai_messages"][:-1],
                    clean_query,
                    image_obj_or_err if valid_img else None,
                )
                st.markdown(ai_reply)

        st.session_state["ai_messages"].append({"role": "assistant", "content": ai_reply})
        st.rerun()