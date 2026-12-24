
import streamlit as st

from database.connection import create_tables, SessionLocal
from database.models import Alert
from database.seed_data import seed_database

from frontend.dashboard import show_dashboard
from frontend.alert_panel import show_alert_panel
from frontend.hcp_profile import show_hcp_profile, show_doctor_directory
from frontend.styles import apply_custom_styles


# ----------------------------------------
# DATABASE INITIALIZATION
# ----------------------------------------

def initialize_database():

    # Create database tables if they do not exist
    create_tables()

    db = SessionLocal()

    try:
        # Check whether CRM alerts already exist
        alert_count = db.query(Alert).count()

        # Seed demonstration data only if database is empty
        if alert_count == 0:
            db.close()
            db = None

            seed_database()

    finally:
        if db is not None:
            db.close()


# Initialize database for local and cloud deployment
initialize_database()


# ----------------------------------------
# STREAMLIT CONFIGURATION
# ----------------------------------------

st.set_page_config(
    page_title="MedConnect | AI CRM Platform",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Apply global styling
apply_custom_styles()


# ----------------------------------------
# SESSION STATE
# ----------------------------------------

defaults = {
    "page": "dashboard",
    "selected_alert_id": None,
    "selected_doctor_id": None,
    "show_ai_dialog": False,
    "analysis_by_alert": {},
    "chat_by_alert": {},
    "ai_error_by_alert": {}
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ----------------------------------------
# SIDEBAR
# ----------------------------------------

with st.sidebar:

    st.markdown(
        """
        <div style="padding: 12px 0 22px 0;">
            <h2 style="color:#1769AA; margin-bottom:0;">
                🏥 MedConnect
            </h2>
            <p style="color:#64748B; font-size:13px;">
                AI-Powered Pharmaceutical CRM
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("##### WORKSPACE")

    if st.button("🏠  Dashboard", use_container_width=True):
        st.session_state["page"] = "dashboard"
        st.rerun()

    if st.button("🔔  CRM Alerts", use_container_width=True):
        st.session_state["page"] = "dashboard"
        st.rerun()

    if st.button("👨‍⚕️  Doctors", use_container_width=True):
        st.session_state["page"] = "doctors"
        st.rerun()

    st.divider()

    st.markdown("##### PLATFORM")
    st.caption("AI Engine: OpenRouter")
    st.caption("Workflow: LangGraph")
    st.caption("Database: SQLite")

    st.divider()

    st.caption("MedConnect v1.0")
    st.caption("CRM Intelligence Workspace")


# ----------------------------------------
# MAIN PAGE NAVIGATION
# ----------------------------------------

if st.session_state["page"] == "dashboard":

    show_dashboard()

elif st.session_state["page"] == "doctors":

    show_doctor_directory()

elif st.session_state["page"] == "alert_panel":

    show_alert_panel()

elif st.session_state["page"] == "hcp_profile":

    show_hcp_profile()
