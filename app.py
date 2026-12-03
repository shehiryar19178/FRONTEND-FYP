import streamlit as st
from streamlit_option_menu import option_menu
from sections.about import about_page
from sections.auth import login_page
from sections.ai_analysis import ai_analysis_view
from sections.profile import profile_page
from sections.appointment import scheduler_page
import base64
import time

# 1. Page Configuration (Must be the very first Streamlit command)
st.set_page_config(
    page_title="MediCo | AI Healthcare & Security Portal",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Initialize Security Session States
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "user_email" not in st.session_state:
    st.session_state["user_email"] = None
if "last_activity" not in st.session_state:
    st.session_state["last_activity"] = time.time()

# Session Timeout Security (Auto-logout after 15 minutes of inactivity)
SESSION_TIMEOUT = 900  # 15 minutes in seconds
if st.session_state["authenticated"]:
    if time.time() - st.session_state["last_activity"] > SESSION_TIMEOUT:
        st.session_state["authenticated"] = False
        st.session_state["user_email"] = None
        st.warning("🔒 Session expired due to inactivity. Please login again.")
    else:
        st.session_state["last_activity"] = time.time()

# 3. Global Professional CSS (Hide Deploy button, style cards & sidebar)
st.markdown(
    """
    <style>
    /* Hide Streamlit default Deploy button & Main Menu */
    .stDeployButton {display: none !important;}
    #MainMenu {visibility: hidden !important;}
    footer {visibility: hidden !important;}

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #1e293b;
        cursor: default !important;
    }

    /* Smooth container padding */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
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
        <div style="text-align:center; padding-top: 10px;">
            <img src="data:image/png;base64,{encoded_string}" alt="MediCo Logo" style="
                width: 115px; 
                height: 115px; 
                border-radius: 50%; 
                border: 3px solid #22c55e;
                box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3);
                margin-bottom: 10px;
            ">
            <h2 style="color: #ffffff; margin: 0; font-family: sans-serif; letter-spacing: 1px;">MediCo</h2>
            <p style="color: #94a3b8; font-size: 12px; margin-bottom: 15px;">Secure AI Healthcare System</p>
        </div>
        """,
        unsafe_allow_html=True
    )

display_sidebar_logo()

# 4. Sidebar Navigation Menu
with st.sidebar:
    # Show Security Status Badge
    if st.session_state["authenticated"]:
        st.success(f"🔓 Verified: {st.session_state.get('user_email', 'User')}")
    else:
        st.info("🔒 Guest Mode (Login Required for Features)")

    menu = option_menu(
        menu_title=None,
        options=["About", "Login", "AI Assistant", "User Profile", "Schedule Appointment"],
        default_index=0,
        icons=["info-circle", "shield-lock", "robot", "person-badge", "calendar-check"],
        styles={
            "container": {"padding": "5px", "background-color": "#1e293b"},
            "icon": {"color": "#22c55e", "font-size": "18px"},
            "nav-link": {
                "font-size": "15px",
                "margin": "6px 0",
                "padding": "10px 14px",
                "border-radius": "8px",
                "color": "#e2e8f0",
                "--hover-color": "#334155",
            },
            "nav-link-selected": {
                "background-color": "#22c55e",
                "color": "#ffffff",
                "font-weight": "600",
                "border-radius": "8px",
            },
        },
    )

    # Logout Button when logged in
    if st.session_state["authenticated"]:
        st.markdown("---")
        if st.button("🚪 Secure Logout", use_container_width=True):
            st.session_state["authenticated"] = False
            st.session_state["user_email"] = None
            st.rerun()

# 5. Centralized Navigation with Route Protection (Security Guard)
content_placeholder = st.container()
PROTECTED_PAGES = ["AI Assistant", "User Profile", "Schedule Appointment"]

def render_page(menu_selection):
    content_placeholder.empty()
    with content_placeholder:
        # Check if user is trying to access a protected page without login
        if menu_selection in PROTECTED_PAGES and not st.session_state["authenticated"]:
            st.error("🚫 **Access Denied (401 Unauthorized):** You must log in to access this medical module.")
            st.info("Please sign in below to verify your identity and unlock AI Analysis, Profile, and Appointments.")
            login_page()
            return

        if menu_selection == "About":
            about_page()
        elif menu_selection == "Login":
            login_page()
        elif menu_selection == "AI Assistant":
            ai_analysis_view()
        elif menu_selection == "User Profile":
            profile_page()
        elif menu_selection == "Schedule Appointment":
            scheduler_page()

render_page(menu)