import streamlit as st
from html import escape

def ss_apply_global_theme():
    st.markdown("""
    <style>
    .stApp {
        background:
            radial-gradient(circle at top left, #f0eaff, transparent 35%),
            linear-gradient(135deg, #f8f7ff, #f1efff);
        color: #242044;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg,#25145f,#351b83);
        border-right: 1px solid rgba(255,255,255,.12);
    }

    [data-testid="stSidebar"] * {
        color: #f8f7ff;
    }

    [data-testid="stSidebar"] button {
        border-radius: 12px !important;
        border: 1px solid transparent !important;
        transition: .2s ease;
    }

    [data-testid="stSidebar"] button:hover {
        background: rgba(139,92,246,.35) !important;
        border-color: rgba(255,255,255,.2) !important;
    }

    [data-testid="stSidebar"] button[kind="primary"] {
        background: linear-gradient(90deg,#7c3aed,#9333ea) !important;
        border-radius: 13px !important;
        box-shadow: 0 5px 16px rgba(139,92,246,.3);
    }

    
    /* SS_SIDEBAR_DESIGN_SYSTEM_V2 */
    [data-testid="stSidebar"] button,
    [data-testid="stSidebar"] button[kind="secondary"],
    [data-testid="stSidebar"] button[kind="tertiary"] {
        background: transparent !important;
        color: #f8f7ff !important;
        border: 1px solid transparent !important;
        border-radius: 12px !important;
        box-shadow: none !important;
        transition: all .2s ease !important;
    }

    [data-testid="stSidebar"] button p,
    [data-testid="stSidebar"] button span,
    [data-testid="stSidebar"] button svg {
        color: #f8f7ff !important;
        fill: #f8f7ff;
    }

    [data-testid="stSidebar"] button:hover {
        background: rgba(139,92,246,.30) !important;
        border-color: rgba(255,255,255,.16) !important;
    }

    [data-testid="stSidebar"] button[kind="primary"],
    [data-testid="stSidebar"] button[kind="primary"]:hover {
        background: linear-gradient(100deg,#7138d4,#963fe8) !important;
        color: white !important;
        border: 1px solid rgba(255,255,255,.18) !important;
        box-shadow: 0 5px 16px rgba(139,92,246,.30) !important;
    }

    [data-testid="stSidebar"] button[kind="primary"] *,
    [data-testid="stSidebar"] button[kind="primary"] svg {
        color: white !important;
        fill: white !important;
    }

    [data-testid="stSidebar"] a[aria-current="page"],
    [data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"] {
        background: linear-gradient(100deg,#7138d4,#963fe8) !important;
        color: white !important;
        border-radius: 12px !important;
    }

    [data-testid="stSidebar"] a {
        color: #f8f7ff !important;
    }

    [data-testid="stSidebar"] button:focus:not(:active) {
        outline-color: rgba(196,181,253,.8) !important;
    }

    
    .block-container {
        max-width: 1500px;
        padding-top: 1.2rem;
        padding-bottom: 2.5rem;
    }

    .ss-banner-v2 {
        padding: 28px 30px;
        margin: 4px 0 14px;
        border-radius: 22px;
        color: white;
        background:
            radial-gradient(circle at 85% 30%,rgba(255,255,255,.18),transparent 22%),
            linear-gradient(105deg,#291568 0%,#5926bc 55%,#176eaa 100%);
        box-shadow: 0 12px 28px rgba(63,24,131,.17);
    }

    .ss-banner-v2 .eyebrow {
        font-size: 11px;
        letter-spacing: .17em;
        font-weight: 800;
        margin-bottom: 12px;
    }

    .ss-banner-v2 .title {
        font-size: 30px;
        font-weight: 850;
        line-height: 1.2;
        margin-bottom: 8px;
    }

    .ss-banner-v2 .subtitle {
        font-size: 15px;
        line-height: 1.6;
        opacity: .96;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 19px;
        border-color: #e2d9f7;
        background: rgba(255,255,255,.75);
        box-shadow: 0 5px 18px rgba(76,29,149,.045);
    }

    div[data-testid="stMetric"] {
        background: linear-gradient(145deg,#fff,#f5f1ff);
        border: 1px solid #e4dcf5;
        border-radius: 17px;
        padding: 15px;
        box-shadow: 0 5px 16px rgba(76,29,149,.06);
    }

    .stSelectbox > div > div,
    .stMultiSelect > div > div,
    .stTextInput input,
    .stNumberInput input {
        border-radius: 12px !important;
    }

    .stButton > button,
    .stDownloadButton > button {
        border-radius: 12px !important;
        font-weight: 650;
        transition: .2s ease;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg,#7138d4,#8b45e9);
        color: white;
        border: none;
    }

    .stDataFrame {
        border: 1px solid #e1d9f2;
        border-radius: 15px;
        overflow: hidden;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 9px;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 12px;
    }

    h1,h2,h3 {
        color: #30205f;
    }
    </style>
    """, unsafe_allow_html=True)


def ss_page_banner(title, subtitle):
    st.markdown(f"""
    <div class="ss-banner-v2">
        <div class="eyebrow">SMARTSIGNAL • HỖ TRỢ PHÂN TÍCH CỔ PHIẾU</div>
        <div class="title">{escape(str(title))}</div>
        <div class="subtitle">{escape(str(subtitle))}</div>
    </div>
    """, unsafe_allow_html=True)

# Backward-compatible interface for existing application modules
def apply_ui_consistency(*args, **kwargs):
    return ss_apply_global_theme()

