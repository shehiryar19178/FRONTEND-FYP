![MediCo Logo](assets/medico_logo(3).png)

# 🏥 MediCo AI — Smart Healthcare & Clinical Diagnostic SaaS Portal

**MediCo AI** is an AI-powered healthcare web platform built with **Python & Streamlit** for Final Year Project (FYP) clinical prototyping. It connects patients with healthcare services through a custom fine-tuned **MediCo AI** clinical assistant, zero-trust Gmail & Bcrypt authentication, private patient health profiles, and an anti-double-booking specialist appointment scheduler.

> **Medical Disclaimer:** While **MediCo AI** provides clinical observations and health insights, it is not a substitute for professional medical advice. Always consult a qualified healthcare professional for diagnosis or treatment.

---

## ✨ Key Features

- **🤖 MediCo AI Clinical Assistant (`sections/ai_analysis.py`):**
  - Conversational ChatGPT-style medical assistant for real-time symptom guidance, health education, and medical scan / lab report image analysis.
  - Includes a **5-message free guest trial** with an automatic **Google (Gmail) Sign-In gate** for unlimited consultations.
  - Modular inference handler (`analyze_with_medico_ai`) engineered for plug-and-play integration with our custom fine-tuned medical LLM endpoint.
- **🔐 Zero-Trust Multi-Mode Authentication (`sections/auth.py`):**
  - **Continue with Google (Gmail):** One-step Gmail verification with isolated OAuth-style session tokens and instant demo sign-in options.
  - **Encrypted Credentials Login:** Bcrypt salted password hashing, real-time password strength meter, 30-second brute-force lockout after 3 failed attempts, and 15-minute idle session timeout.
  - **Evaluator / Supervisor Demo Mode:** Instant one-click verified access for live FYP presentations.
- **📅 Specialist Appointment Scheduler (`sections/appointment.py`):**
  - Browse verified specialists across Cardiology, Dermatology, Pediatrics, Neurology, Gynecology, and Orthopedics.
  - Real-time **anti-double-booking validation** (prevents overlapping doctor slots and past-time bookings).
  - Generates an instant **On-Screen Digital Confirmation Slip** with a unique token (`#MC-XXXX`) and optional `.txt` receipt download.
- **👤 Patient Health Profile (`sections/profile.py`):**
  - Manage medical history, allergies, and active prescriptions securely.
  - Privacy-first PII email masking toggle, 20-day identity edit cooldown, and live consultation history tracking.
- **🗄️ Dual-Engine Database Support (`utils.py`):**
  - Supports **PostgreSQL** in production and automatically falls back to **SQLite** locally with automatic table creation (`users`, `user_profiles`, `appointments`).

---

## 📂 Project Structure

```text
FRONTEND-FYP/
├── app.py                     # Main entry point, dark SaaS sidebar, route guard & session timeout
├── utils.py                   # Dual-engine database connector (PostgreSQL / SQLite)
├── requirements.txt           # Python dependencies
├── README.md                  # Project documentation
├── .env                       # Environment variables (API_KEY, DB credentials - ignored in Git)
├── assets/                    # Brand logo & verified specialist avatars
└── sections/
    ├── about.py               # Platform overview, KPI summary cards & quick CTAs
    ├── ai_analysis.py         # MediCo AI chat interface, image upload & Gmail trial gate
    ├── auth.py                # Gmail Sign-In, Bcrypt Login/Signup & Evaluator Demo
    ├── appointment.py         # Doctor booking portal, slot validation & digital slip
    └── profile.py             # Patient medical records, PII masking & password reset