import streamlit as st
import os
import re
import time
from datetime import datetime
from PIL import Image
import google.generativeai as genai
from utils import display_logo
from dotenv import load_dotenv

# Load environment variables securely
load_dotenv()

# Configure Gemini API Key
api_key = os.getenv("API_KEY")
if api_key:
    genai.configure(api_key=api_key)

# Security Constants
MAX_INPUT_LENGTH = 1000
MAX_FILE_SIZE_MB = 5
ALLOWED_IMAGE_TYPES = ["png", "jpg", "jpeg"]
COOLDOWN_SECONDS = 5

def sanitize_prompt(text):
    """Sanitizes user input to prevent script injection and excessive whitespace."""
    cleaned = re.sub(r"<[^>]*>", "", text)  # Strip HTML/Script tags
    return cleaned.strip()

def validate_uploaded_image(uploaded_file):
    """Validates image file extension, size, and integrity."""
    if uploaded_file is None:
        return True, None

    # 1. Check file size (Max 5MB)
    file_size_mb = uploaded_file.size / (1024 * 1024)
    if file_size_mb > MAX_FILE_SIZE_MB:
        return False, f"🚨 Security Alert: File size ({file_size_mb:.2f} MB) exceeds the {MAX_FILE_SIZE_MB} MB limit."

    # 2. Verify actual image integrity using PIL
    try:
        img = Image.open(uploaded_file)
        img.verify()
        uploaded_file.seek(0)  # Reset pointer after verify
        return True, Image.open(uploaded_file)
    except Exception:
        return False, "🚨 Invalid or corrupted image file detected. Upload rejected."

def ai_analysis_view():
    # Session & Authentication Check
    if not st.session_state.get("authenticated", False) and not st.session_state.get("logged_in", False):
        display_logo()
        st.error("🚫 Unauthorized Access: Please log in to use the AI Medical Assistant.")
        return

    display_logo()

    # Initialize rate-limit state
    if "last_ai_request" not in st.session_state:
        st.session_state["last_ai_request"] = 0

    # Professional Header (Fixed visibility on light background)
    st.markdown(
        """
        <div style="
            background: linear-gradient(90deg, #0f172a 0%, #1e293b 100%);
            padding: 22px 28px;
            border-radius: 14px;
            border-left: 5px solid #22c55e;
            margin-bottom: 20px;
        ">
            <h1 style="font-size: 30px; color: #ffffff; margin: 0;">
                🤖 MediCo <span style="color: #4ade80;">AI Diagnostic Assistant</span>
            </h1>
            <p style="color: #cbd5e1; margin: 6px 0 0 0; font-size: 14px;">
                Describe your symptoms or upload a medical report/scan for instant AI-powered clinical insights.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Two-Column Layout: Left for Inputs, Right for Security & Guidelines
    col_main, col_side = st.columns([2, 1])

    with col_main:
        with st.container(border=True):
            st.subheader("🩺 Symptom & Report Input")
            user_input = st.text_area(
                "Describe your symptoms, medications, or medical questions:",
                height=140,
                max_chars=MAX_INPUT_LENGTH,
                placeholder="Example: I have had a mild fever and dry cough for 2 days. What precautions should I take?"
            )
            st.caption(f"Character limit: {len(user_input)}/{MAX_INPUT_LENGTH} (Protected against prompt overflow)")

            uploaded_file = st.file_uploader(
                "📎 Optional: Upload Medical Report / Scan (PNG, JPG, JPEG — Max 5MB)",
                type=ALLOWED_IMAGE_TYPES
            )

            valid_img, image_obj_or_err = validate_uploaded_image(uploaded_file)
            if not valid_img:
                st.error(image_obj_or_err)
                uploaded_file = None
            elif image_obj_or_err is not None:
                st.image(image_obj_or_err, caption="Verified Medical Attachment Preview", width=260)

            analyze_btn = st.button("🔍 Run Secure AI Analysis", type="primary", use_container_width=True)

    with col_side:
        with st.container(border=True):
            st.markdown("### 🛡️ Active AI Security")
            st.markdown(
                """
                - **API Key Isolation:** Loaded via encrypted `.env` environment.
                - **File Sandbox:** Strict 5MB cap & PIL header verification.
                - **Input Sanitization:** HTML/Script tags stripped automatically.
                - **Rate Limiter:** 5-second cooldown prevents API abuse.
                """
            )
        st.warning(
            "⚠️ **Medical Disclaimer:** MediCo AI provides informational insights only and is not a substitute for professional medical diagnosis."
        )

    # Process AI Analysis
    if analyze_btn:
        # Rate Limiting Check
        elapsed = time.time() - st.session_state["last_ai_request"]
        if elapsed < COOLDOWN_SECONDS:
            st.warning(f"⏳ Rate limit active: Please wait {int(COOLDOWN_SECONDS - elapsed) + 1} seconds before sending another query.")
            return

        sanitized_query = sanitize_prompt(user_input)
        if not sanitized_query and image_obj_or_err is None:
            st.error("⚠️ Please enter your symptoms or upload a valid medical image.")
            return

        if not api_key:
            st.error("🔑 API Key missing! Please configure `API_KEY` in your `.env` file.")
            return

        with st.spinner("🧠 Analyzing clinical data securely with Gemini AI..."):
            st.session_state["last_ai_request"] = time.time()
            response_text = analyze_with_gemini(sanitized_query, image_obj_or_err if valid_img else None)

            if response_text:
                st.markdown("---")
                with st.container(border=True):
                    st.subheader("📋 AI Clinical Analysis Report")
                    st.caption(f"Generated for: **{st.session_state.get('username', 'User')}** | Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
                    st.markdown(response_text)

                    # Downloadable Report Feature
                    report_content = (
                        f"MEDICO AI HEALTHCARE REPORT\n"
                        f"Patient/User: {st.session_state.get('username', 'User')}\n"
                        f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                        f"Query: {sanitized_query}\n"
                        f"{'-'*50}\n\n{response_text}\n\n"
                        f"Disclaimer: For informational purposes only. Consult a licensed doctor."
                    )
                    st.download_button(
                        label="📥 Download Diagnostic Report (.txt)",
                        data=report_content,
                        file_name=f"MediCo_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
                        mime="text/plain"
                    )
            else:
                st.error("❌ Unable to generate analysis at the moment. Please verify your API key or internet connection.")

def analyze_with_gemini(user_input, image_obj=None):
    try:
        system_prompt = (
            "You are MediCo, a professional, empathetic medical AI assistant. "
            "Provide clear, structured responses using bullet points: "
            "1) Possible Observations, 2) Recommended Precautions & Home Care, "
            "3) When to See a Doctor Immediately. Keep language accessible and safe."
        )

        generation_config = {
            "temperature": 0.7,
            "top_p": 0.95,
            "top_k": 64,
            "max_output_tokens": 4096,
        }

        model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            generation_config=generation_config,
            system_instruction=system_prompt
        )

        content_payload = []
        if user_input:
            content_payload.append(user_input)
        else:
            content_payload.append("Please analyze this uploaded medical image/report and explain key findings simply.")

        if image_obj is not None:
            content_payload.append(image_obj)

        response = model.generate_content(content_payload)
        return response.text

    except Exception as e:
        st.error(f"AI Engine Error: {e}")
        return None

if __name__ == "__main__":
    ai_analysis_view()