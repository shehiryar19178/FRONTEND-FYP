import streamlit as st
from streamlit_option_menu import option_menu
from sections.about import about_page
from sections.auth import login_page
from sections.ai_analysis import ai_analysis_view
from sections.profile import profile_page
from sections.appointment import scheduler_page
import base64
import time

# 1. Page Configuration
st.set_page_config(
    page_title="MediCo | AI Healthcare Portal",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Initialize Session States
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "user_email" not in st.session_state:
    st.session_state["user_email"] = None
if "last_activity" not in st.session_state:
    st.session_state["last_activity"] = time.time()
if "guest_chat_count" not in st.session_state:
    st.session_state["guest_chat_count"] = 0
if "redirect_to_login" not in st.session_state:
    st.session_state["redirect_to_login"] = False

# Auto-logout after 15 minutes of inactivity
SESSION_TIMEOUT = 900
if st.session_state["authenticated"]:
    if time.time() - st.session_state["last_activity"] > SESSION_TIMEOUT:
        st.session_state["authenticated"] = False
        st.session_state["user_email"] = None
        st.warning("🔒 Session expired due to inactivity. Please login again.")
    else:
        st.session_state["last_activity"] = time.time()

# 3. Clean Global CSS
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Hide Streamlit default header, menu & footer */
    .stDeployButton, #MainMenu, footer, header[data-testid="stHeader"] {
        display: none !important;
    }

    .stApp {
        background-color: #f8fafc;
    }

    /* Dark Sleek Sidebar */
    [data-testid="stSidebar"] {
        background-color: #0f172a !important;
        border-right: 1px solid #1e293b;
    }

    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 2rem !important;
        max-width: 1240px;
    }

    /* Primary Emerald Button */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        padding: 0.55rem 1.2rem !important;
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.25) !important;
        transition: all 0.25s ease !important;
    }
    div.stButton > button[kind="primary"]:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 20px rgba(16, 185, 129, 0.38) !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

def display_sidebar_logo():
    file_path = "assets/medico_logo(3).png"
    with open(file_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read()).decode()

    st.sidebar.markdown(
        f"""
        <div style="text-align:center; padding-top: 8px; padding-bottom: 10px;">
            <img src="data:image/png;base64,{encoded_string}" alt="MediCo Logo" style="
                width: 92px; 
                height: 92px; 
                border-radius: 50%; 
                border: 2.5px solid #10b981;
                box-shadow: 0 6px 18px rgba(16, 185, 129, 0.28);
                margin-bottom: 10px;
            ">
            <h2 style="color: #ffffff; margin: 0; font-size: 20px; font-weight: 700;">MediCo AI</h2>
            <p style="color: #94a3b8; font-size: 11.5px; margin-bottom: 8px;">Smart Healthcare Assistant</p>
        </div>
        """,
        unsafe_allow_html=True
    )

display_sidebar_logo()

# 4. Sidebar Navigation Menu
with st.sidebar:
    if st.session_state["authenticated"]:
        st.markdown(
            f"""
            <div style="background: rgba(16, 185, 129, 0.15); border: 1px solid rgba(16, 185, 129, 0.4);
                        padding: 10px 12px; border-radius: 10px; margin-bottom: 14px; color: #6ee7b7; font-size: 12.5px;">
                🔓 <b>Signed In:</b> {st.session_state.get('user_email', 'User')}
            </div>
            """,
            unsafe_allow_html=True
        )

    default_idx = 2 if st.session_state.get("redirect_to_login", False) else 0
    if st.session_state.get("redirect_to_login", False):
        st.session_state["redirect_to_login"] = False

    menu = option_menu(
        menu_title=None,
        options=["About", "AI Assistant", "Login", "User Profile", "Schedule Appointment"],
        default_index=default_idx,
        icons=["house-door", "chat-dots", "google", "person-circle", "calendar-check"],
        styles={
            "container": {"padding": "4px", "background-color": "#0f172a", "border-radius": "12px"},
            "icon": {"color": "#34d399", "font-size": "17px"},
            "nav-link": {
                "font-size": "14.5px",
                "font-weight": "500",
                "margin": "5px 0",
                "padding": "11px 14px",
                "border-radius": "10px",
                "color": "#e2e8f0",
                "background-color": "#0f172a",
                "--hover-color": "#1e293b",
            },
            "nav-link-selected": {
                "background-color": "#10b981",
                "color": "#ffffff",
                "font-weight": "600",
                "border-radius": "10px",
            },
        },
    )

    if st.session_state["authenticated"]:
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state["authenticated"] = False
            st.session_state["user_email"] = None
            st.rerun()

# 5. Page Routing
content_placeholder = st.container()
PROTECTED_PAGES = ["User Profile", "Schedule Appointment"]

def render_page(menu_selection):
    content_placeholder.empty()
    with content_placeholder:
        if menu_selection in PROTECTED_PAGES and not st.session_state["authenticated"]:
            st.warning("🔒 **Login Required:** Please sign in with Gmail or your account to view your Profile and Appointments.")
            login_page()
            return

        if menu_selection == "About":
            about_page()
        elif menu_selection == "AI Assistant":
            ai_analysis_view()
        elif menu_selection == "Login":
            login_page()
        elif menu_selection == "User Profile":
            profile_page()
        elif menu_selection == "Schedule Appointment":
            scheduler_page()

render_page(menu)