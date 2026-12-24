
import streamlit as st


def apply_custom_styles():

    st.markdown("""
    <style>

    /* Main application */
    .stApp {
        background-color: #F5F7FB;
        color: #1E293B;
    }

    /* Main content spacing */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1450px;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E5E7EB;
    }

    /* Headings */
    h1, h2, h3 {
        color: #172B4D;
        font-weight: 650;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E5EAF1;
        padding: 18px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
    }

    [data-testid="stMetricValue"] {
        color: #1769AA;
        font-weight: 700;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 8px;
        border: 1px solid #D7E0EA;
        font-weight: 600;
        transition: 0.2s ease;
    }

    .stButton > button[kind="primary"] {
        background-color: #1769AA;
        color: white;
        border: none;
    }

    .stButton > button:hover {
        border-color: #1769AA;
        color: #1769AA;
    }

    /* Containers */
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 12px;
        border-color: #E5EAF1;
        background-color: #FFFFFF;
    }

    /* Data tables */
    [data-testid="stDataFrame"] {
        border: 1px solid #E5EAF1;
        border-radius: 10px;
    }

    /* Inputs */
    .stTextInput input,
    .stSelectbox div[data-baseweb="select"] {
        border-radius: 8px;
    }

    /* Divider */
    hr {
        border-color: #E5EAF1;
    }

    </style>
    """, unsafe_allow_html=True)
