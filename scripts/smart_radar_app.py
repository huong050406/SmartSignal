
import json
import math
import sqlite3
from datetime import datetime
from pattern_education import PATTERN_GUIDES, display_pattern_guide
from zoneinfo import ZoneInfo

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from radar_day5 import (
    DB, VN, STATUS, DURATION,
    read_all, build_radar
)

from patterns_day3 import TERMS, get_pivots, detect_one
from scripts.scores_day6 import pattern_direction as d6_pattern_direction
from pattern_plot import detailed_chart
from ssi_daily_sync import synchronize, recent_auto_attempt, now_local, latest_allowed_day, SyncError
from learning_sim_pages import render_scenarios, render_paper, render_lessons, render_explainer
from s8_expansion_page import render_s8_expansion

# Tu dien S7/S8 de hien thi, KHONG thay ma pattern trong SQLite.
VN.update(TERMS)

st.set_page_config(
    page_title="SmartSignal",
    layout="wide"
)


# =========================
# SMARTSIGNAL DESIGN SYSTEM 2026
# =========================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800;900&display=swap');
:root{--ss-violet:#5b21b6;--ss-deep:#211448;--ss-ink:#17223d;--ss-muted:#40516d;--ss-border:#d9def1;--ss-surface:#ffffff}
html,body,[class*="css"],div[data-testid="stApp"],button,input,select,textarea{font-family:'Be Vietnam Pro','Segoe UI',sans-serif!important}
[data-testid="stAppViewContainer"]{background:radial-gradient(ellipse at 83% 0%,#ece5ff 0%,transparent 40%),linear-gradient(125deg,#f5f7ff 0%,#f8faff 48%,#f3efff 100%);color:var(--ss-ink)}
[data-testid="stMainBlockContainer"],.block-container{max-width:1660px;padding-top:1.25rem;padding-bottom:4rem}
[data-testid="stSidebar"]{background:linear-gradient(170deg,#ffffff 0%,#f7f4ff 65%,#ece8ff 100%);border-right:1px solid #d9d4ee;box-shadow:6px 0 30px rgba(35,21,89,.055)}
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{padding-top:1.4rem}
[data-testid="stSidebar"] div.stButton>button{background:transparent!important;color:#30234e!important;border:1px solid transparent!important;text-align:left!important;justify-content:flex-start!important;padding-left:15px!important;font-size:.93rem!important;font-weight:700!important;min-height:46px!important;border-radius:11px!important;box-shadow:none!important}
[data-testid="stSidebar"] div.stButton>button:hover{background:#ebe3ff!important;color:#4c1d95!important;border-color:#d9c9ff!important}
[data-testid="stSidebar"] div.stButton>button[kind="primary"], [data-testid="stSidebar"] div.stButton>button[data-testid="stBaseButton-primary"]{background:linear-gradient(100deg,#692de0,#5123bd)!important;color:#fff!important;border:1px solid #622ada!important;box-shadow:0 6px 14px rgba(83,36,177,.24)!important}
[data-testid="stSidebar"] div.stButton>button[kind="primary"] p,[data-testid="stSidebar"] div.stButton>button[data-testid="stBaseButton-primary"] p{color:white!important}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{color:#465472!important;line-height:1.6!important}
h1,h2,h3,h4,h5{color:var(--ss-deep)!important;letter-spacing:-.03em!important;font-weight:850!important}
h1{font-size:2rem!important}h2{font-size:1.52rem!important}h3{font-size:1.2rem!important}
p,li,span,label{line-height:1.6} [data-testid="stMarkdownContainer"] p{color:#293655;font-size:.96rem}
[data-testid="stCaptionContainer"] p,small{color:#53617c!important;font-size:.81rem!important}
[data-testid="stMetric"]{background:linear-gradient(135deg,#fff 45%,#f1ecff 100%);border:1px solid #d9d8f0;border-top:3px solid #8b5cf6;border-radius:17px;padding:18px 20px;box-shadow:0 10px 26px rgba(44,26,98,.085)}
[data-testid="stMetricLabel"] p{color:#3c4563!important;font-size:.83rem!important;font-weight:750!important}
[data-testid="stMetricValue"]{color:#2b1b64!important;font-weight:900!important;font-size:2rem!important;letter-spacing:-.035em}
[data-testid="stVerticalBlockBorderWrapper"]{border-radius:16px!important;border-color:#d8d8ef!important;background:linear-gradient(140deg,#ffffff 0%,#faf9ff 100%)!important;box-shadow:0 6px 22px rgba(53,35,109,.055)}
[data-testid="stExpander"]{border-radius:14px!important;border:1px solid #d7d8eb!important;background:#fff!important;box-shadow:0 4px 15px rgba(46,31,102,.045)}
[data-testid="stExpander"] details summary{font-weight:750!important;color:#2c205c!important;background:#f8f6ff!important;padding:4px 8px!important}
[data-testid="stDataFrame"]{border:1px solid #d8d9eb;border-radius:13px;overflow:hidden;background:#fff;box-shadow:0 5px 14px rgba(39,28,87,.04)}
[data-testid="stSelectbox"]>div,[data-testid="stMultiSelect"]>div,[data-testid="stNumberInput"]>div{border-radius:11px}
[data-baseweb="select"]>div,[data-baseweb="input"]>div{background:#fff!important;border-color:#c9cde4!important}
[data-testid="stWidgetLabel"] p{color:#2c3255!important;font-weight:750!important;font-size:.85rem!important}
div.stButton>button{border-radius:12px!important;border:1px solid #cbc9e9!important;background:#fff!important;color:#402886!important;font-weight:750!important;min-height:2.75rem!important;transition:background .16s,box-shadow .16s,transform .16s}
div.stButton>button:hover{border-color:#8053ed!important;background:#f2ebff!important;color:#5025bb!important;box-shadow:0 5px 16px rgba(94,49,189,.14)!important}
div.stButton>button[kind="primary"],div.stButton>button[data-testid="stBaseButton-primary"]{background:linear-gradient(110deg,#8246ed,#5921c8)!important;border:1px solid #6f36dc!important;color:#fff!important;box-shadow:0 7px 17px rgba(92,36,188,.24)!important}
div.stButton>button[kind="primary"] p,div.stButton>button[data-testid="stBaseButton-primary"] p{color:white!important}
div.stButton>button[kind="primary"]:hover,div.stButton>button[data-testid="stBaseButton-primary"]:hover{background:linear-gradient(110deg,#7437e5,#481ba9)!important;transform:translateY(-1px)!important}
[data-testid="stAlert"]{border-radius:12px!important;border-width:1px!important}
[data-testid="stAlert"] p{color:#273856!important;font-weight:600!important}
[data-testid="stTabs"] [data-baseweb="tab"]{font-weight:750!important;color:#3a3258!important}
.ss-eyebrow{color:#6330ce;font-size:.77rem;text-transform:uppercase;letter-spacing:.14em;font-weight:900}
.ss-hero{padding:23px 28px;border:1px solid #cfc0f2;border-left:6px solid #7943e7;border-radius:18px;background:linear-gradient(110deg,#ffffff 35%,#eee6ff 100%);box-shadow:0 9px 26px rgba(76,42,165,.08);margin:0 0 17px}
.ss-hero h2{font-size:1.72rem;margin:.3rem 0 .45rem;font-weight:900;color:#29185a!important}
.ss-hero p{margin:0;color:#454268!important;font-size:.97rem;font-weight:550}
.ss-section{font-size:1.22rem;font-weight:900;color:#25134f;margin:1.25rem 0 .68rem;padding-left:12px;border-left:5px solid #8148f2;line-height:1.45}
.ss-guide-note{background:linear-gradient(100deg,#fff6e7,#fffaf3);border-left:5px solid #d97706;border-radius:12px;padding:17px 20px;color:#683c0c;font-size:.94rem;font-weight:650;line-height:1.8}
.ss-sidebar-logo{font-size:1.45rem;font-weight:900;color:#351673;margin-bottom:5px;letter-spacing:-.04em}
.ss-sidebar-sub{font-size:.78rem;color:#4d5674;margin-bottom:23px;font-weight:600}
.ss-nav-label{font-weight:850;font-size:.72rem;letter-spacing:.1em;color:#655383;margin-bottom:9px}
.ss-step{display:inline-block;font-weight:900;color:#ffffff;background:linear-gradient(110deg,#8b5cf6,#5921c7);padding:5px 11px;border-radius:9px;margin-bottom:9px;font-size:.76rem;letter-spacing:.06em}
.ss-guide-head{background:linear-gradient(105deg,#42218c 0%,#7544dd 68%,#9569ee 100%);color:#fff;padding:28px 30px;border-radius:18px;margin:12px 0 25px;box-shadow:0 12px 24px rgba(79,39,168,.2)}
.ss-guide-head h2{color:#fff!important;font-size:1.9rem!important;margin:0 0 9px!important}
.ss-guide-head p{color:#f4edff!important;margin:0;font-weight:550}
.ss-guide-card-title{font-size:1.08rem;color:#25134f;font-weight:850;margin:0 0 9px}
.ss-guide-card-body{color:#394866;line-height:1.75;font-size:.91rem}
@media(max-width:900px){.block-container{padding:1rem}.ss-hero{padding:14px}h1{font-size:1.55rem!important}.ss-guide-head{padding:16px}}
.ss-mode-current,.ss-mode-history{padding:17px 21px;border-radius:15px;margin:10px 0 16px;line-height:1.65}
.ss-mode-current{background:linear-gradient(100deg,#ebf9f5,#f4fbff);border:1px solid #a7e4cc;border-left:5px solid #13876a;color:#14513d}
.ss-mode-history{background:linear-gradient(100deg,#f3edff,#faf8ff);border:1px solid #cab8f3;border-left:5px solid #7042db;color:#39246d}
.ss-mode-current strong,.ss-mode-history strong{letter-spacing:.06em;font-size:.94rem}
.ss-mode-current p,.ss-mode-history p{margin:5px 0 0;color:#34445d!important}

/* Newcomer readability; preserve layout without overwriting charts */
[data-testid="stMarkdownContainer"] p{font-size:1.06rem!important;line-height:1.8!important}
[data-testid="stWidgetLabel"] p{font-size:1rem!important}
[data-testid="stCaptionContainer"] p{font-size:.92rem!important;line-height:1.65!important}
[data-testid="stRadio"] label p{font-size:1.02rem!important}
[data-testid="stSidebar"] button p{font-size:1.02rem!important}
/* D6 multi-pattern confluence: information hierarchy and contrast */
.ss-conf-card{border-radius:18px;border:1px solid #cec4ef;background:linear-gradient(115deg,#f8f6ff,#ffffff);padding:18px 20px;margin:15px 0 17px;box-shadow:0 7px 22px rgba(43,24,94,.08)}
.ss-conf-heading{color:#24104c;font-size:1.06rem;font-weight:900;margin-bottom:6px}
.ss-conf-meta{color:#475272;font-size:.88rem;line-height:1.7;font-weight:550}
.ss-conf-badge{display:inline-block;font-size:.77rem;letter-spacing:.02em;font-weight:850;padding:5px 11px;border-radius:999px;margin:0 7px 8px 0}
.ss-conf-agree{background:#d9f7e8;color:#075a3a;border:1px solid #8cdbb5}
.ss-conf-conflict{background:#fff0dd;color:#89440b;border:1px solid #f3bc78}
.ss-conf-neutral{background:#e9e9f5;color:#474265;border:1px solid #d0cae6}
.ss-conf-positive{color:#05603d;font-weight:850}.ss-conf-negative{color:#a33b2d;font-weight:850}
.ss-conf-peer{padding:10px 13px;border-radius:10px;background:#ffffff;border:1px solid #e3dff0;margin:7px 0;color:#26234c;font-weight:650;font-size:.91rem}

/* Customer-first UI: clear navigation and hierarchy */
.ss-customer-header{background:linear-gradient(112deg,#26124d,#48248e 68%,#6840bc);border-radius:21px;padding:25px 29px;margin-bottom:10px;box-shadow:0 14px 28px rgba(49,22,104,.17)}
.ss-customer-header .ss-eyebrow{color:#d6c6ff!important;font-size:.72rem;letter-spacing:.15em}
.ss-customer-header h2{color:#fff!important;font-size:1.83rem!important;margin:8px 0 8px!important;font-weight:900!important}
.ss-customer-header p{color:#f0eaff!important;font-size:.97rem!important;max-width:940px;margin:0!important;line-height:1.7}
.ss-freshness{background:#fff;border:1px solid #d6d7ea;border-radius:13px;padding:11px 16px;color:#243453;font-weight:600;font-size:.86rem;margin-bottom:15px}
.ss-freshness b{color:#341974}.ss-freshness-dot{color:#7a4be4;font-weight:900;margin:0 10px}.ss-freshness-note{color:#5f6880;font-weight:500}
.ss-feature-number{font-size:1.03rem;font-weight:900;color:#7136cd;letter-spacing:.12em;margin:4px 0 9px}
.ss-feature-title{color:#261343;font-size:1.17rem;font-weight:900;margin-bottom:8px}
.ss-feature-subtitle{color:#3c4663;font-size:.93rem;line-height:1.8;min-height:3.7rem;margin-bottom:15px}
[data-testid="stSidebar"] .ss-sidebar-sub{line-height:1.55!important}

/* Readability upgrade for desktop: no changes to analytical data */
html, body, [data-testid="stAppViewContainer"], [data-testid="stMarkdownContainer"] {font-size:17px!important;}
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li{font-size:1.07rem!important;line-height:1.74!important;color:#1b2740!important;}
[data-testid="stCaptionContainer"] p, [data-testid="stCaptionContainer"] span, small{font-size:.93rem!important;line-height:1.58!important;color:#485771!important;}
[data-testid="stWidgetLabel"] p{font-size:1.02rem!important;color:#212c48!important;font-weight:800!important;}
[data-testid="stSidebar"] div.stButton>button{font-size:1.03rem!important;min-height:49px!important;}
[data-testid="stSidebar"] .ss-sidebar-sub{font-size:.88rem!important;}
[data-testid="stMetricLabel"] p{font-size:.99rem!important;}
[data-testid="stMetricValue"]{font-size:2.12rem!important;}
[data-testid="stExpander"] details summary p{font-size:1.01rem!important;}
[data-testid="stAlert"] p{font-size:1.04rem!important;line-height:1.65!important;}
.ss-section{font-size:1.36rem!important;}
.ss-conf-meta,.ss-conf-peer{font-size:1rem!important;}
.ss-guide-card-body,.ss-feature-subtitle{font-size:1.03rem!important;}
[data-testid="stDataFrame"]{font-size:1rem!important;}
@media(max-width:820px){[data-testid="stMarkdownContainer"] p{font-size:1rem!important;}[data-testid="stCaptionContainer"] p{font-size:.86rem!important;}}

/* SmartSignal readability pass: desktop and responsive, preserve data and calculations */
html,body,[data-testid="stAppViewContainer"]{font-size:19px!important;}
[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li{font-size:1.15rem!important;line-height:1.85!important;color:#17243e!important;}
[data-testid="stMarkdownContainer"] h1{font-size:2.35rem!important;line-height:1.3!important;}
[data-testid="stMarkdownContainer"] h2{font-size:1.9rem!important;line-height:1.35!important;}
[data-testid="stMarkdownContainer"] h3{font-size:1.55rem!important;line-height:1.4!important;}
[data-testid="stMarkdownContainer"] h4{font-size:1.3rem!important;line-height:1.45!important;}
[data-testid="stCaptionContainer"] p,[data-testid="stCaptionContainer"] span{font-size:1.0rem!important;color:#3f4d68!important;}
[data-testid="stWidgetLabel"] p{font-size:1.14rem!important;font-weight:800!important;color:#14243d!important;}
[data-testid="stSidebar"] div.stButton>button{font-size:1.14rem!important;min-height:55px!important;}
[data-testid="stExpander"] details summary p{font-size:1.17rem!important;font-weight:800!important;}
[data-testid="stAlert"] p{font-size:1.13rem!important;}
[data-testid="stMetricLabel"] p{font-size:1.1rem!important;}
.stSelectbox [data-baseweb="select"] *, .stTextInput input, .stRadio label p {font-size:1.08rem!important;}
.ss-section{font-size:1.5rem!important;}
.ss-knowledge-intro{font-size:1.2rem;line-height:1.75;font-weight:600;color:#253453;padding:14px 18px;border-left:5px solid #7c3aed;background:#f6f2ff;border-radius:9px;margin:12px 0 17px;}
.ss-knowledge-footer{padding:14px 18px;border-radius:12px;background:#fff7e9;color:#643a0b;font-size:1.07rem;line-height:1.7;margin:14px 0;}
@media(max-width:850px){[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li{font-size:1.04rem!important;}[data-testid="stWidgetLabel"] p{font-size:1.02rem!important;}}
</style>
""", unsafe_allow_html=True)

# =========================
# 1. CAU HINH VA DIEU HUONG
# =========================

PAGES = ["Tổng quan", "Smart Radar", "Chart Analyzer", "Pattern Academy", "Trade Lab", "Kịch bản giá", "Giao dịch ảo", "Học từ đầu", "Giải thích thị trường", "Thư viện kiến thức", "Khám phá mẫu hình giá", "Hướng dẫn"]

OUTCOME_VN = {
    "SUCCESS": "Thành công",
    "FAILURE": "Thất bại",
    "NO_TOUCH": "Chưa chạm ngưỡng",
    "AMBIGUOUS": "Chưa rõ kết quả",
    "CENSORED": "Chưa đủ dữ liệu",
    "DIRECTION_UNKNOWN": "Chưa rõ hướng",
    "FORMATION_INVALIDATED": "Mẫu hình mất hiệu lực",
    "FORMATION_PENDING": "Chờ xác nhận",
    "NOT_EVALUATED": "Chưa đánh giá"
}

# Nhóm nội dung dành cho người sử dụng; không thay đổi mã D3/S7/S8.
CANDLE_CODES = {
    'DOJI', 'HAMMER', 'INVERTED_HAMMER', 'HANGING_MAN',
    'SHOOTING_STAR', 'BULLISH_ENGULFING', 'BEARISH_ENGULFING',
    'BULLISH_HARAMI', 'BEARISH_HARAMI', 'MORNING_STAR',
    'EVENING_STAR', 'PIERCING', 'DARK_CLOUD_COVER'
}


def nhom_mau_hinh(code):
    return 'Mẫu hình nến (S7)' if str(code) in CANDLE_CODES else 'Mẫu hình giá (S8)'


def tim_mau_hinh(text, query):
    # Tìm không phân biệt dấu tiếng Việt, cho phép tìm bằng mã hoặc tên.
    import unicodedata
    def normal(x):
        chars = unicodedata.normalize('NFD', str(x).lower().replace('đ', 'd'))
        return ''.join(c for c in chars if unicodedata.category(c) != 'Mn')
    return normal(query.strip()) in normal(text)


def muc_uu_tien_lich_su(row):
    """Ưu tiên xem lại cấu trúc có căn cứ hình học, KHÔNG ước lượng tỉ lệ thắng.

    Không đọc outcome của D4 hoặc giá ở các phiên sau ngày tín hiệu.
    """
    status = str(row.get('latest_status', '')).upper()
    score = {'CONFIRMED': 50, 'CANDIDATE': 31,
             'FORMING': 18, 'BREAKOUT_WEAK': 26,
             'INVALIDATED': 4, 'EXPIRED': 4}.get(status, 10)
    try:
        attrs = json.loads(row.get('attributes_json') or '{}')
        if not isinstance(attrs, dict):
            attrs = {}
    except (TypeError, ValueError):
        attrs = {}
    anchors = attrs.get('anchors')
    if isinstance(anchors, list) and len(anchors) >= 2:
        score += 12
    if any(isinstance(attrs.get(k), list) and len(attrs[k]) == 2
           for k in ('upper_points', 'lower_points', 'neck_points')):
        score += 10
    if str(row.get('start_date', '')) and str(row.get('available_date', '')):
        score += 4
    if status in ('INVALIDATED', 'EXPIRED'):
        score = min(score, 14)
    return (round(min(score, 100)),
            'Cao' if score >= 65 else ('Trung bình' if score >= 35 else 'Thấp'))

def ten_mau(x):
    return VN.get(str(x), str(x).replace("_", " ").title())

def ten_trang_thai(x):
    return STATUS.get(str(x), str(x))

# Nhom ket qua de hieu cho khach hang; nhan D4 nguyen goc van duoc giu.
KET_QUA_NHOM = ("Tất cả", "Thành công", "Thất bại", "Chưa có kết luận")

def nhom_ket_qua(x):
    code = str(x).strip().upper()
    if code == "SUCCESS":
        return "Thành công"
    if code == "FAILURE":
        return "Thất bại"
    # Bao gom pending, censored, ambiguous, invalidated, unknown va gia tri thieu.
    return "Chưa có kết luận"

def ten_ket_qua(x):
    return OUTCOME_VN.get(str(x), "Chưa đánh giá" if pd.isna(x) else str(x))

def chuyen_trang(page, symbol=None, event=None):
    # Callback chay truoc khi widget trang duoc tao lai
    st.session_state.page_d5 = page

    if symbol is not None:
        st.session_state.active_symbol_d5 = symbol

    if event is not None:
        st.session_state.active_event_d5 = event

    # Gan gia tri truoc lan Streamlit tao lai cac widget chuyen trang.
    if symbol is not None and page == "Chart Analyzer":
        st.session_state.chart_symbol_d5 = symbol
        st.session_state.chart_current_symbol = symbol
        st.session_state.chart_live_event_id = str(event["event_id"]) if event is not None and event.get("event_id") is not None else st.session_state.get("chart_live_event_id")
        st.session_state.chart_mode_d5 = "Tín hiệu hiện tại"
    if symbol is not None and page == "Pattern Academy":
        st.session_state.academy_symbol_d5 = symbol

st.session_state.setdefault("page_d5", "Tổng quan")
st.session_state.setdefault("active_symbol_d5", None)
st.session_state.setdefault("active_event_d5", None)

DECISION_VN = {"MUA": "MUA (mô phỏng)", "BAN": "BÁN (mô phỏng)", "CHO": "CHỜ"}

# Góc nhìn theo dõi: phân lớp GIẢI THÍCH từ điểm D6 đã lưu,
# tuyệt đối không đổi quyết định MUA/BÁN/CHỜ và không ghi database.
# 12 điểm là ngưỡng hiển thị định hướng, KHÔNG phải ngưỡng giao dịch.
THEO_DOI_MARGIN = 12.0

def goc_nhin_d6(score):
    if not score:
        return 'Chưa chấm', 'Chưa có điểm D6 cho sự kiện này.'
    decision = str(score.get('decision') or 'CHO')
    if decision == 'MUA':
        return 'MUA', 'Đã đáp ứng các điều kiện MUA của D6.'
    if decision == 'BAN':
        return 'BÁN', 'Đã đáp ứng các điều kiện BÁN của D6.'
    bull = _safe_number(score.get('bull_score'))
    bear = _safe_number(score.get('bear_score'))
    direction = str(score.get('pattern_direction') or '').upper()
    conflict = score.get('confluence_status') == 'MÂU THUẪN'
    if conflict:
        return 'Tín hiệu trái chiều', 'Có mẫu hình khác hướng; không nên suy ra kịch bản duy nhất.'
    diff = bull - bear
    if diff >= THEO_DOI_MARGIN and direction != 'DOWN':
        return 'Theo dõi tăng', f'Điểm tăng vượt điểm giảm {diff:.1f}; D6 vẫn CHỜ do chưa đủ điều kiện xác nhận hoặc ngưỡng giao dịch.'
    if diff <= -THEO_DOI_MARGIN and direction != 'UP':
        return 'Theo dõi giảm', f'Điểm giảm vượt điểm tăng {-diff:.1f}; D6 vẫn CHỜ do chưa đủ điều kiện xác nhận hoặc ngưỡng giao dịch.'
    if abs(diff) >= THEO_DOI_MARGIN:
        return 'Tín hiệu trái chiều', 'Điểm kỹ thuật nghiêng ngược hướng mẫu hình; cần kiểm tra trên biểu đồ.'
    return 'Trung lập', f'Chênh lệch hai phía chỉ {abs(diff):.1f} điểm, chưa có ưu thế rõ.'


# Muc uu tien kiem chung mau hinh (KHONG la xac suat dung).
# Chi dung du lieu da biet tai as-of, khong dung nhan ket qua tuong lai D4.
# Khong thay doi D3, D6 hoac gia tri diem trong SQLite.
def xep_uu_tien_mau_hinh(radar_rows, score_map, bars_df):
    if radar_rows.empty:
        return radar_rows.copy()
    out = radar_rows.copy()
    dates_by_symbol = {str(sym): sorted(str(d) for d in group['trading_date'].unique())
                       for sym, group in bars_df.groupby('symbol')}
    records = out.to_dict('records')
    # Gan co CAN KIEM TRA TRUNG, khong tu dong gop boi chua co fingerprint pivot.
    duplicate_candidates = set()
    for i, row in enumerate(records):
        for j in range(i):
            other = records[j]
            if str(row.get('symbol')) != str(other.get('symbol')) or str(row.get('pattern')) != str(other.get('pattern')):
                continue
            trading_dates = dates_by_symbol.get(str(row.get('symbol')), [])
            date_indices = {d:k for k,d in enumerate(trading_dates)}
            a = date_indices.get(str(row.get('available_date')))
            b = date_indices.get(str(other.get('available_date')))
            if a is not None and b is not None and abs(a-b) <= 5:
                duplicate_candidates.add(str(row.get('event_id')))
                duplicate_candidates.add(str(other.get('event_id')))
    rank_data = []
    for row in records:
        event_id = str(row.get('event_id'))
        status = str(row.get('latest_status') or '').upper()
        points = {'CONFIRMED':45, 'CANDIDATE':27, 'FORMING':14, 'BREAKOUT_WEAK':20}.get(status, 0)
        why = []
        if status in ('INVALIDATED', 'EXPIRED'):
            points = 0
            why.append('Cau truc het hieu luc')
        elif status == 'CONFIRMED':
            why.append('Da xac nhan theo quy tac D3')
        elif status == 'CANDIDATE':
            why.append('Chua co breakout xac nhan')
        else:
            why.append('Dang hinh thanh / chua hoan tat')
        dates = dates_by_symbol.get(str(row.get('symbol')), [])
        date_index = {d:k for k,d in enumerate(dates)}
        idx = date_index.get(str(row.get('available_date')))
        age = len(dates)-1-idx if idx is not None else None
        if age is not None and status not in ('INVALIDATED','EXPIRED'):
            if age <= 3:
                points += 15
            elif age <= 10:
                points += 8
            else:
                why.append('Su kien khong con moi')
        score = score_map.get(event_id)
        if score and str(score.get('asof_date')) == str(dates[-1] if dates else ''):
            bull = _safe_number(score.get('bull_score'))
            bear = _safe_number(score.get('bear_score'))
            direction = str(score.get('pattern_direction') or '').upper()
            margin = bull-bear
            if direction in ('UP','DOWN'):
                same = (direction == 'UP' and margin >= 15) or (direction == 'DOWN' and margin <= -15)
                opposite = (direction == 'UP' and margin <= -15) or (direction == 'DOWN' and margin >= 15)
                if same:
                    points += 12
                    why.append('Chi bao D6 dong huong')
                elif opposite:
                    points -= 20
                    why.append('Chi bao D6 trai huong')
            cf = str(score.get('confluence_status') or '').upper()
            if any(t in cf for t in ('MÂU THUẪN','MAU THUAN','CONFLICT')):
                points -= 15
                why.append('Cac mau hinh lien quan mau thuan')
            elif any(t in cf for t in ('ĐỒNG THUẬN','DONG THUAN','AGREE')):
                points += 5
                why.append('Co dong thuan mau hinh D6')
        if event_id in duplicate_candidates:
            points -= 8
            why.append('Co su kien cung loai gan ngay: can doi chieu pivot')
        points = max(0,min(100,points))
        if status in ('INVALIDATED', 'EXPIRED'):
            level = 'Thấp'
        elif points >= 65:
            level = 'Cao'
        elif points >= 38:
            level = 'Trung bình'
        else:
            level = 'Thấp'
        rank_data.append((points,level,'; '.join(why)))
    out['uu_tien_diem_noi_bo'] = [x[0] for x in rank_data]
    out['uu_tien_mau_hinh'] = [x[1] for x in rank_data]
    out['uu_tien_ly_do'] = [x[2] for x in rank_data]
    return out.sort_values(['uu_tien_diem_noi_bo','status_date','available_date'],
                           ascending=[False,False,False],kind='stable')

@st.cache_data(show_spinner=False)
def tai_diem_d6(mtime):
    # Chi doc bang diem; khong can chay lai D1-D4.
    with sqlite3.connect(f"file:{DB.resolve().as_posix()}?mode=ro", uri=True) as con:
        available = con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='signal_scores_day6'").fetchone()
        if not available:
            return pd.DataFrame()
        return pd.read_sql_query("SELECT * FROM signal_scores_day6", con)

def _safe_number(value, default=0.0):
    try:
        n = float(value)
        return n if pd.notna(n) else default
    except (TypeError, ValueError):
        return default


def _confluence_payload(score):
    # Strictly read stored, D6-audited confluence. Never infer support from
    # nearby chart patterns or from D4 future outcomes.
    status = score.get('confluence_status')
    if not isinstance(status, str) or not status.strip():
        return None
    raw = score.get('confluence_peers_json')
    try:
        peers = json.loads(raw) if isinstance(raw, str) and raw else {}
    except (ValueError, TypeError):
        peers = {}
    if not isinstance(peers, dict):
        peers = {}
    return status, peers.get('agree') or [], peers.get('oppose') or []


def hien_dong_thuan_d6(score, compact=False):
    """Render confluence actually saved to D6, keyed by event_id."""
    if not score:
        return
    parsed = _confluence_payload(score)
    if parsed is None:
        st.info('Chưa có kết quả kết hợp mẫu hình của sự kiện này trong dữ liệu phân tích đang lưu.')
        return
    status, agrees, opposes = parsed
    cls = 'ss-conf-agree' if status == 'ĐỒNG THUẬN' else ('ss-conf-conflict' if status == 'MÂU THUẪN' else 'ss-conf-neutral')
    from html import escape
    status_txt = escape(str(status))
    note_txt = escape(str(score.get('confluence_note') or 'Chưa có ghi chú.'))
    st.markdown(f'<div class="ss-conf-card"><div class="ss-conf-heading">◎ Phân tích đồng thuận nhiều mẫu hình</div><span class="ss-conf-badge {cls}">{status_txt}</span><div class="ss-conf-meta">{note_txt}</div></div>',unsafe_allow_html=True)
    bonus_up = _safe_number(score.get('confluence_bonus_bull'))
    bonus_down = _safe_number(score.get('confluence_bonus_bear'))
    base_up = _safe_number(score.get('base_bull_score'), None)
    base_down = _safe_number(score.get('base_bear_score'), None)
    if base_up is not None and base_down is not None:
        c1,c2,c3,c4 = st.columns(4)
        c1.metric('Điểm ban đầu · Tăng',f'{base_up:g}')
        c2.metric('Điểm ban đầu · Giảm',f'{base_down:g}')
        c3.metric('Cộng đồng thuận · Tăng',f'+{bonus_up:g}')
        c4.metric('Cộng đồng thuận · Giảm',f'+{bonus_down:g}')
        st.caption('Điểm cuối cùng có giới hạn 100; CHỜ không tự chuyển thành MUA/BÁN chỉ vì được cộng điểm đồng thuận.')
    if not compact:
        with st.expander(f'Xem các mẫu hình liên quan · {len(agrees)} cùng hướng / {len(opposes)} trái hướng', expanded=bool(agrees or opposes)):
            if not agrees and not opposes:
                st.caption('Không có mẫu hình khác nhóm phù hợp cửa sổ kết hợp 5 phiên hoặc sự kiện có hướng trung lập.')
            for label, entries in [('Cùng hướng',agrees),('Trái hướng',opposes)]:
                if entries:
                    st.markdown(f'**{label}**')
                    for item in entries[:5]:
                        pat = ten_mau(item.get('pattern', ''))
                        dist = item.get('distance_sessions', '—')
                        state = ten_trang_thai(item.get('status',''))
                        st.markdown(f'- **{pat}** · {state} · cách {dist} phiên')
            st.caption('Các mẫu hình liên quan được lưu theo từng lần đánh giá; không phải các tín hiệu giao dịch độc lập. Các mẫu hình trung lập và trùng nhóm không được cộng điểm.')


def hien_chi_tiet_diem(event_id, score_lookup):
    """Hien diem dung event_id, khong gan nhan D6 cho cac ca lich su khac."""
    score = score_lookup.get(str(event_id))
    st.subheader("Vì sao hệ thống đưa ra đánh giá này?")
    if score is None:
        st.info("Dấu hiệu này chưa có điểm phân tích trong lần quét gần nhất. Vui lòng chọn một sự kiện hiện tại khác.")
        return
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Điểm tăng", f"{float(score['bull_score']):.1f}/100")
    c2.metric("Điểm giảm", f"{float(score['bear_score']):.1f}/100")
    c3.metric("Chênh lệch điểm", f"{float(score['score_margin']):.1f}")
    c4.metric("Đánh giá", DECISION_VN.get(score['decision'], score['decision']))
    watch_label, watch_note = goc_nhin_d6(score)
    if str(score.get('decision')) == 'CHO':
        st.markdown(f'**Góc nhìn theo dõi: {watch_label}** · Quyết định D6 chính thức: **CHỜ**')
        st.caption(watch_note)
    else:
        st.caption(watch_note)
    st.caption(f"Mẫu hình: {ten_mau(score['pattern'])} · Dữ liệu chấm: {score['asof_date']} · Phiên giá: {score['bar_date']}")
    hien_dong_thuan_d6(score)
    if score.get('warning'):
        st.warning(str(score['warning']))
    try:
        parts = json.loads(score.get('explanation_json') or '[]')
    except (ValueError, TypeError):
        parts = []
    if isinstance(parts, list) and parts:
        df = pd.DataFrame(parts)
        cols = [x for x in ['group','bullish','bearish','explanation'] if x in df]
        df = df[cols].rename(columns={
            'group':'Yếu tố', 'bullish':'Điểm tăng',
            'bearish':'Điểm giảm', 'explanation':'Giải thích'
        })
        st.dataframe(df, hide_index=True, width='stretch')
    st.caption("Cách hiểu: hệ thống tổng hợp xu hướng, động lượng, khối lượng, phân kỳ và các mẫu hình có liên quan. Muốn được đánh giá MUA/BÁN theo mô hình, mẫu hình chính phải xác nhận và điểm cần vượt ngưỡng. Các điểm này chưa phải xác suất thắng.")

# =========================
# 2. DOC DU LIEU
# =========================

@st.cache_data(show_spinner=False)
def tai_du_lieu(mtime):
    return read_all(DB)

# =========================
# DỮ LIỆU SSI - MANUAL + AUTO CHECK
# =========================
# Đồng bộ SSI thủ công: vẫn dùng logic cũ; lịch Windows phụ trách tự cập nhật D1-D8.
def run_sync(should_apply=False):
    try:
        with st.spinner("Đang kiểm tra dữ liệu SSI..."):
            info = synchronize(apply=should_apply, auto=False)
        if info['errors']:
            st.error(f"SSI lỗi ở {len(info['errors'])} mã. Chưa thêm nến.")
        elif info['inserted']:
            st.success(f"Đã thêm {info['inserted']} nến mới và sao lưu SQLite.")
            st.warning("Nến mới đã vào D1; cần chạy pipeline D2-D8 trước khi đọc tín hiệu mới. Dùng: python -m scripts.daily_pipeline --rebuild")
            tai_du_lieu.clear()
            tai_diem_d6.clear()
        elif info['status'] == 'READY':
            st.info(f"SSI phát hiện {info['fetched_new']} nến mới. Chưa ghi vào database.")
        else:
            st.info(f"SSI: {info['status']} · {info['fetched_new']} nến mới.")
        st.json(info, expanded=False)
    except Exception as exc:
        st.error(f"Không đồng bộ được SSI: {exc}")

with st.sidebar:
    st.markdown('<div class="ss-sidebar-logo">◈ SmartSignal</div><div class="ss-sidebar-sub">Công cụ quan sát và học phân tích cổ phiếu</div>', unsafe_allow_html=True)
    st.markdown('<div class="ss-nav-label">KHÁM PHÁ SMARTSIGNAL</div>', unsafe_allow_html=True)
    navs = [('⌂','Tổng quan'),('◎','Smart Radar'),('⌁','Chart Analyzer'),('◈','Kịch bản giá'),('▱','Pattern Academy'),('◈','Trade Lab'),('▣','Giao dịch ảo'),('✎','Học từ đầu'),('♧','Giải thích thị trường')]
    for glyph, pname in navs:
        st.button(f"{glyph}  {pname}", use_container_width=True, type='primary' if st.session_state.page_d5 == pname else 'secondary', key=f'nav_{pname}', on_click=chuyen_trang, args=(pname,))
    st.divider()
    st.button('▤  Thư viện 32 mẫu hình', use_container_width=True, type='primary' if st.session_state.page_d5 == 'Thư viện kiến thức' else 'secondary', key='nav_library', on_click=chuyen_trang, args=('Thư viện kiến thức',))
    st.button('◇  Khám phá 68 mẫu hình giá', use_container_width=True, type='primary' if st.session_state.page_d5 == 'Khám phá mẫu hình giá' else 'secondary', key='nav_s8_expand', on_click=chuyen_trang, args=('Khám phá mẫu hình giá',))
    st.button('▤  Bắt đầu & Hướng dẫn', use_container_width=True, type='primary' if st.session_state.page_d5 == 'Hướng dẫn' else 'secondary', key='nav_help', on_click=chuyen_trang, args=('Hướng dẫn',))
    st.caption('Mới sử dụng? Hãy mở **Bắt đầu & Hướng dẫn** trước. Các kết quả chỉ mang tính tham khảo.')

# Tất cả tác vụ kỹ thuật được ẩn khỏi màn hình chính để khách hàng tập trung vào cách dùng.
# Task Scheduler tiếp tục tự cập nhật D1-D8; Streamlit không chạy nền ghi SQLite.

if not DB.exists():
    st.error("Không tìm thấy data/smartsignal.db")
    st.stop()

try:
    bars, ind, piv, div, events, hist, academy, snapshots = (
        tai_du_lieu(DB.stat().st_mtime_ns)
    )
except Exception as ex:
    st.error(f"Không đọc được dữ liệu: {ex}")
    st.stop()

latest = str(bars["trading_date"].max())
# Ban ghi OHLCV moi hon indicators: canh bao de khong dung nham tin hieu cu.
if not ind.empty and str(ind['trading_date'].max()) < latest:
    st.error("Nến SSI đã mới hơn chỉ báo D2. Radar/Pattern Academy/Trade Lab chưa đồng bộ; "
             "cần tái tính D2–D8 trước khi kết luận tín hiệu hiện tại.")
symbols = sorted(bars["symbol"].unique())
try:
    if (not events.empty and 'detector_version' in events.columns
            and events.detector_version.eq('slide_s7_s8_32_rules_2026_11').any()):
        old_ids = set(academy.event_id.astype(str)) if not academy.empty else set()
        new_ids = set(events.event_id.astype(str))
        if old_ids != new_ids:
            st.warning('Bộ nhận diện D3 mới đã được lưu, nhưng Pattern Academy D4 '
                       'chưa khớp. Hãy tái tính D4–D8 trước khi sử dụng '
                       'điểm và backtest như kết quả hiện hành.')
except (AttributeError, KeyError):
    pass
try:
    diem_d6 = tai_diem_d6(DB.stat().st_mtime_ns)
except Exception as ex:
    diem_d6 = pd.DataFrame()
    st.warning(f"Không đọc được bảng điểm D6: {ex}")
score_lookup = (
    {str(x['event_id']): x for x in diem_d6.to_dict('records')}
    if not diem_d6.empty else {}
)
if diem_d6.empty:
    st.info("Chưa có bảng điểm D6. Chạy: python -m scripts.scores_day6")
elif 'asof_date' in diem_d6 and not diem_d6['asof_date'].eq(latest).all():
    st.warning("Bảng điểm D6 không khớp phiên dữ liệu cuối. Chạy lại scores_day6 để đồng bộ, không sử dụng điểm cũ làm tín hiệu hiện tại.")

today = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date()
age = (today - pd.to_datetime(latest).date()).days

page = st.session_state.page_d5

# Trạng thái dễ hiểu thay vì thuật ngữ nội bộ D1-D8.
indicators_current = (not ind.empty and str(ind['trading_date'].max()) == latest)
scores_current = (not diem_d6.empty and 'asof_date' in diem_d6.columns
                  and diem_d6['asof_date'].eq(latest).all())
customer_status = 'Phân tích đã cập nhật' if indicators_current and scores_current else 'Cần đồng bộ kết quả phân tích'
from html import escape as html_escape
page_title = {
    'Tổng quan': 'Khám phá SmartSignal',
    'Smart Radar': 'Tìm tín hiệu cổ phiếu',
    'Chart Analyzer': 'Đọc biểu đồ & mẫu hình',
    'Pattern Academy': 'Học mẫu hình từ cơ bản',
    'Trade Lab': 'Thử nghiệm ý tưởng giao dịch',
    'Thư viện kiến thức': 'Thư viện kiến thức 32 mẫu hình',
    'Khám phá mẫu hình giá': 'Khám phá các mẫu hình giá mở rộng',
    'Hướng dẫn': 'Bắt đầu cùng SmartSignal',
    'Kịch bản giá': 'Khám phá các kịch bản giá',
    'Giao dịch ảo': 'Phòng thực hành chứng khoán',
    'Học từ đầu': 'Học chứng khoán từng bước',
    'Giải thích thị trường': 'Giải thích tín hiệu dễ hiểu',
}
page_subtitle = {
    'Tổng quan': 'Không cần biết phân tích kỹ thuật từ trước. Chọn điều bạn muốn làm, SmartSignal sẽ dẫn đường.',
    'Smart Radar': 'Xem thị trường đang xuất hiện dấu hiệu nào; mỗi dòng là một sự kiện, không phải lệnh mua bán.',
    'Chart Analyzer': 'Kiểm tra mẫu hình trên biểu đồ gần nhất hoặc xem lại những mẫu hình từng xuất hiện.',
    'Pattern Academy': 'Hiểu hình dạng, ý nghĩa và tình huống sử dụng các mẫu hình nến và giá.',
    'Trade Lab': 'Xem một quy tắc giao dịch từng hoạt động thế nào trong dữ liệu quá khứ.',
    'Thư viện kiến thức': 'Tra cứu và học đủ 13 mẫu hình nến Nhật cùng 19 mẫu hình giá, có ví dụ nhận diện và điều kiện xác nhận.',
    'Khám phá mẫu hình giá': 'Thư viện 68 nhóm mẫu hình, trong đó các thuật toán mới đang ở chế độ nghiên cứu.',
    'Hướng dẫn': 'SmartSignal là gì, bắt đầu từ đâu và đọc kết quả thế nào cho đúng.',
    'Kịch bản giá': 'Quan sát điều kiện vượt kháng cự hoặc thủng hỗ trợ trên nến SSI, không dự đoán chắc chắn.',
    'Giao dịch ảo': 'Dùng tiền giả lập để học đặt lệnh từng phiên mà không mua bán thật.',
    'Học từ đầu': 'Bài học ngắn, câu hỏi thực hành và thuật ngữ thông dụng dành cho người mới.',
    'Giải thích thị trường': 'Diễn giải giá, khối lượng và chỉ báo từ dữ liệu SSI; không đoán nguyên nhân hay phát lệnh.',
}
st.markdown(f'<div class="ss-customer-header"><div class="ss-eyebrow">SMARTSIGNAL · HỖ TRỢ PHÂN TÍCH CỔ PHIẾU</div><h2>{html_escape(page_title[page])}</h2><p>{html_escape(page_subtitle[page])}</p></div>', unsafe_allow_html=True)
st.markdown(f'<div class="ss-freshness">📅 Dữ liệu giá gần nhất: <b>{html_escape(latest)}</b> <span class="ss-freshness-dot">•</span> {html_escape(customer_status)} <span class="ss-freshness-note">(dữ liệu cuối phiên, không phải thời gian thực)</span></div>', unsafe_allow_html=True)

# =========================
# 3. HAM VE BIEU DO CHUNG
# =========================

def _nearby_comparison(primary, other, dates, limit=20):
    """Two events of SAME stock, within N trading sessions; no future information used."""
    if str(primary.get('symbol')) != str(other.get('symbol')):
        return False
    if str(primary.get('event_id')) == str(other.get('event_id')):
        return False
    pos = {str(day): i for i, day in enumerate(dates)}
    d1 = pos.get(str(primary.get('available_date')))
    d2 = pos.get(str(other.get('available_date')))
    return d1 is not None and d2 is not None and abs(d1 - d2) <= limit


def _select_comparison(primary, candidate_rows, symbol, namespace):
    """Explicit user choice: one auxiliary pattern, never a silent 'confluence' claim."""
    days = (bars[bars.symbol == symbol]
            .sort_values('trading_date').trading_date.astype(str).tolist())
    options = [r for r in candidate_rows if _nearby_comparison(primary, r, days)]
    by_id = {str(r['event_id']): r for r in options}
    st.caption('Có thể chồng tối đa **hai mẫu hình** cùng mã và cách nhau tối đa 20 phiên. Mỗi mẫu có màu riêng; không tự cộng thêm điểm D6.')
    selected = st.selectbox('Mẫu hình thứ hai (tùy chọn)',
        [''] + list(by_id), key=namespace,
        format_func=lambda eid: 'Không chồng mẫu hình khác' if not eid else
        f"{ten_mau(by_id[eid]['pattern'])} · {by_id[eid]['available_date']} · {ten_trang_thai(by_id[eid].get('latest_status'))}")
    return by_id.get(selected)


def _show_pattern_knowledge(event, historical=False, title=None):
    if event is None:
        return
    name = ten_mau(event.get('pattern'))
    with st.expander(title or f'📖 Kiến thức: {name}', expanded=True):
        st.caption(f"{nhom_mau_hinh(event.get('pattern'))} · {ten_trang_thai(event.get('latest_status'))} · {event.get('available_date', '')}")
        guide = PATTERN_GUIDES.get(str(event.get('pattern')))
        if guide:
            display_pattern_guide(st, event['pattern'], guide, historical=historical)
        else:
            st.info('Chưa có thuyết minh đã kiểm chứng cho mẫu hình này.')


# Chart Analyzer: geometry is sourced from D3 event metadata, never guessed from plotted price.
_SWING_SHAPES = {
    'DOUBLE_TOP', 'DOUBLE_BOTTOM', 'TRIPLE_TOP', 'TRIPLE_BOTTOM',
    'HEAD_SHOULDERS', 'INVERSE_HEAD_SHOULDERS'
}

def _d3_event_attrs(event):
    """Read original D3 geometry even if D5 Radar omitted attributes_json."""
    if not event:
        return {}
    raw = event.get('attributes_json')
    try:
        meta = json.loads(raw) if isinstance(raw, str) and raw.strip() else (raw if isinstance(raw, dict) else {})
        if isinstance(meta, dict) and (meta.get('anchors') or meta.get('upper_points') or meta.get('lower_points')):
            return meta
    except (ValueError, TypeError):
        pass
    event_id = str(event.get('event_id', '')).strip()
    if not event_id:
        return {}
    try:
        # Read only, never modify existing D1-D8 tables.
        from pathlib import Path as _Path
        uri = f"file:{_Path(DB).resolve().as_posix()}?mode=ro"
        con = sqlite3.connect(uri, uri=True)
        try:
            result = con.execute('SELECT attributes_json FROM pattern_events WHERE event_id=?', (event_id,)).fetchone()
        finally:
            con.close()
        meta = json.loads(result[0]) if result and result[0] else {}
        return meta if isinstance(meta, dict) else {}
    except (sqlite3.Error, ValueError, TypeError):
        return {}


def _d3_nodes(meta, full_bars, visible_dates=None):
    """Pivot D3 gốc, chỉ lấy giá/ngày có thật, sắp xếp theo phiên."""
    nodes = {}
    dates = full_bars['trading_date'].astype(str).tolist()
    for pt in meta.get('anchors', []):
        if not isinstance(pt, dict):
            continue
        try:
            i, y = int(pt['index']), float(pt['price'])
            if not (0 <= i < len(dates) and math.isfinite(y)):
                continue
            if visible_dates is not None and dates[i] not in visible_dates:
                continue
            nodes[i] = (i, dates[i], y, str(pt.get('label') or 'Điểm xoay'))
        except (ValueError, TypeError, KeyError):
            continue
    return [nodes[i] for i in sorted(nodes)]


def _extra_confirmed_pivots(major, pivots, full_bars, cutoff, density):
    """Đỉnh/đáy bổ trợ đã được xác nhận <= ngày nhận diện D3.

    Không thay thế anchors gốc và không suy đoán điểm neo mới của D3.
    Chỉ dùng pivot SSI/D2 trong từng khoảng giữa hai anchor đã có.
    """
    if density == 'Chỉ điểm chính' or pivots is None or pivots.empty or len(major) < 2:
        return []
    day_index = {str(d): i for i, d in enumerate(full_bars['trading_date'].astype(str))}
    try:
        eligible = pivots[pivots['confirmed_date'].astype(str) <= str(cutoff)]
    except (KeyError, TypeError):
        return []
    eligible = eligible[eligible['pivot_date'].astype(str).isin(day_index)]
    all_candidates = {}
    for _, q in eligible.iterrows():
        try:
            day = str(q['pivot_date']); i = day_index[day]
            price = float(q['price']); direction = str(q['direction']).upper()
            if math.isfinite(price) and direction in ('HIGH','LOW'):
                all_candidates[i] = (i, day, price, direction)
        except (KeyError, ValueError, TypeError):
            continue
    # Chọn các điểm phụ lệch rõ khỏi đoạn thẳng nối hai anchor,
    # giới hạn độ dày để nến và đường biên không bị che khuất.
    max_per_section = 2 if density == 'Rõ cấu trúc' else 4
    relative_min = .012 if density == 'Rõ cấu trúc' else .006
    chosen = []
    for m0, m1 in zip(major, major[1:]):
        i0, i1 = m0[0], m1[0]
        if i1-i0 < 5:
            continue
        candidates=[]
        for i in range(i0+2, i1-1):
            if i not in all_candidates:
                continue
            item=all_candidates[i]
            baseline=m0[2]+(m1[2]-m0[2])*(i-i0)/(i1-i0)
            deviation=abs(item[2]-baseline)
            if deviation >= relative_min*max(abs(baseline),1):
                candidates.append((deviation,item))
        candidates.sort(key=lambda x:x[0],reverse=True)
        section=[]
        for _,point in candidates:
            if all(abs(point[0]-prev[0]) >= 3 for prev in section):
                section.append(point)
                if len(section)>=max_per_section:
                    break
        chosen.extend(section)
    return sorted(chosen,key=lambda x:x[0])


def _draw_d3_path(fig, meta, kind, full_bars, visible_dates, color, label,
                  pivots=None, cutoff=None, density='Rõ cấu trúc'):
    """Nối các mốc D3 và nhịp bổ trợ đã xác nhận, không giới hạn 4 điểm.

    Mốc lớn A/B/C... là anchors nguyên bản; chấm nhỏ chỉ là pivot phụ.
    Không biến pivot bổ trợ thành bằng chứng thuật toán D3 đã nhận diện.
    """
    if kind in CANDLE_CODES:
        return 0
    major = _d3_nodes(meta, full_bars)
    if len(major) < 2:
        return 0
    cutoff = str(cutoff or full_bars['trading_date'].iloc[-1])
    extras = _extra_confirmed_pivots(major, pivots, full_bars, cutoff, density)
    # Giữ vị trí và giá mốc D3 bất biến, chỉ chèn pivot phụ ở giữa.
    primary_indices = {m[0] for m in major}
    nodes = sorted(major + [e for e in extras if e[0] not in primary_indices],key=lambda q:q[0])
    # Dòng đường có thể bị cắt khỏi khung xem; tránh nối qua khoảng không nhìn thấy.
    visible = [n for n in nodes if n[1] in visible_dates]
    if len(visible) >= 2:
        xs=[n[1] for n in visible]; ys=[n[2] for n in visible]
        fig.add_trace(go.Scatter(
            x=xs,y=ys,mode='lines',line=dict(color=color,width=3.7),
            hoverinfo='skip',showlegend=False,legendgroup=label
        ),row=1,col=1)
        fig.add_trace(go.Scatter(
            x=xs,y=ys,mode='lines',line=dict(color='white',width=1.6),
            name=f'{label} · Cấu trúc giá ({len(visible)} điểm)',legendgroup=label,
            hovertemplate='Ngày %{x}<br>Giá %{y:,.0f}<extra>'+label+'</extra>'
        ),row=1,col=1)
    extra_visible=[n for n in extras if n[1] in visible_dates and n[0] not in primary_indices]
    if extra_visible:
        fig.add_trace(go.Scatter(
            x=[n[1] for n in extra_visible],y=[n[2] for n in extra_visible],
            mode='markers',name=f'{label} · Pivot phụ (đã xác nhận)',
            marker=dict(color=color,size=3,opacity=.55),legendgroup=label,
            hovertemplate='Pivot phụ %{x}<br>Giá %{y:,.0f}<extra>Nhịp bổ trợ, không phải mốc D3</extra>'
        ),row=1,col=1)
    # A, B, C, D... của thuật toán luôn nổi bật hơn điểm bổ trợ.
    for j, (_idx, day, price, detail) in enumerate(major):
        if day not in visible_dates:
            continue
        letter=chr(65+j) if j<26 else str(j+1)
        fig.add_trace(go.Scatter(
            x=[day],y=[price],mode='markers',showlegend=False,
            marker=dict(color=color,size=5,line=dict(color='white',width=.8)),
            hovertemplate=f'Mốc D3 {letter} · {detail}<br>%{{x}}<br>%{{y:,.0f}}<extra>{label}</extra>',
            legendgroup=label
        ),row=1,col=1)
        fig.add_annotation(
            x=day,y=price,text=f'<b>{letter}</b>',showarrow=True,
            arrowhead=0,ax=(-12 if j%2==0 else 12),ay=(-17 if j%2==0 else 17),
            bgcolor='rgba(255,255,255,0.90)',bordercolor=color,borderwidth=.8,
            borderpad=1,font=dict(color='#17223d',size=9),arrowcolor=color,
            row=1,col=1
        )
    return len(major)


def _draw_d3_boundaries(fig, meta, kind, full_bars, visible_dates, color, label):
    """Nổi bật 2 cạnh thực tế của S8 (không ngoại suy đến phiên tương lai)."""
    if kind in CANDLE_CODES:
        return 0
    anchors = _d3_nodes(meta, full_bars)
    if not anchors:
        return 0
    first, last = anchors[0][0], anchors[-1][0]
    count = 0
    for key, title in [('upper_points', 'Kháng cự'), ('lower_points', 'Hỗ trợ')]:
        pts = meta.get(key)
        if not isinstance(pts, list) or len(pts) != 2:
            continue
        try:
            (i0, v0), (i1, v1) = pts
            i0, i1 = int(i0), int(i1)
            v0, v1 = float(v0), float(v1)
            if i0 == i1 or not (math.isfinite(v0) and math.isfinite(v1)):
                continue
            left = max(first, min(i0, i1))
            right = last
            candidates = [i for i in range(left, right + 1) if 0 <= i < len(full_bars)
                          and str(full_bars.at[i, 'trading_date']) in visible_dates]
            if len(candidates) < 2:
                continue
            a, b = candidates[0], candidates[-1]
            at = lambda i: v0 + (v1 - v0) * (i - i0) / (i1 - i0)
            fig.add_trace(go.Scatter(
                x=[full_bars.at[a, 'trading_date'], full_bars.at[b, 'trading_date']],
                y=[at(a), at(b)], mode='lines',
                line=dict(color=color, width=3.5, dash='dash' if key == 'lower_points' else 'solid'),
                name=f'{label} · {title} D3',
                hovertemplate=f'{title}: %{{y:,.0f}}<extra>{label}</extra>'
            ), row=1, col=1)
            count += 1
        except (ValueError, TypeError, IndexError, KeyError, OverflowError):
            continue
    return count


def _draw_neckline(fig, meta, kind, full_bars, visible_dates, color, label):
    """A short 1-bar segment from D3 is extended through the pattern's last anchor only."""
    if str(kind) not in _SWING_SHAPES:
        return False
    pts = meta.get('neck_points')
    anchors = meta.get('anchors') or []
    if not isinstance(pts, list) or len(pts) != 2:
        return False
    try:
        (i0, y0), (i1, y1) = pts
        i0,i1=int(i0),int(i1);y0,y1=float(y0),float(y1)
        if i0 == i1 or not all(math.isfinite(y) for y in (y0,y1)):
            return False
        ends=[int(pt['index']) for pt in anchors if isinstance(pt,dict) and 'index' in pt]
        # Extend a neckline only through already observed pattern geometry;
        # never assume future prices.
        end=max([i0,i1]+ends)
        start=min(i0,i1)
        viable=[i for i in range(start,end+1) if 0 <= i < len(full_bars) and str(full_bars.at[i,'trading_date']) in visible_dates]
        if len(viable)<2:
            return False
        a,b=viable[0],viable[-1]
        interp=lambda i:y0+(y1-y0)*(i-i0)/(i1-i0)
        fig.add_trace(go.Scatter(
            x=[full_bars.at[a,'trading_date'],full_bars.at[b,'trading_date']],
            y=[interp(a),interp(b)], mode='lines',
            line=dict(color=color, width=2.8, dash='dash'),
            name=f'{label} · neckline D3',
            hovertemplate='%{y:,.0f} · neckline<extra>'+label+'</extra>'
        ), row=1,col=1)
        return True
    except (IndexError, KeyError, TypeError, ValueError, OverflowError):
        return False


def ve_bieu_do(symbol, event=None, history_mode=False, n=110, show_scenarios=False, projection_direction=None, projection_conflict=False, history_wide=False, secondary_event=None, show_all_pivots=False, structure_density="Rõ cấu trúc"):
    g = bars[bars.symbol == symbol].copy()

    if g.empty:
        st.warning("Không có dữ liệu giá.")
        return

    g = g.sort_values("trading_date").reset_index(drop=True)

    g = g.merge(
        ind[ind.symbol == symbol],
        on=["symbol", "trading_date"],
        how="left",
        suffixes=("", "_indicator")
    )

    dates = list(g.trading_date)
    positions = {d: i for i, d in enumerate(dates)}

    if history_mode and event is not None:
        event_date = str(event.get('available_date', latest))
        pos = positions.get(event_date, len(g) - 1)
        beginning = positions.get(str(event.get('start_date', '')), pos)
        if secondary_event is not None:
            alt_pos = positions.get(str(secondary_event.get('available_date')), pos)
            alt_begin = positions.get(str(secondary_event.get('start_date')), alt_pos)
            beginning = min(beginning, alt_begin)
            pos = max(pos, alt_pos)
        if history_wide:
            left = max(0, min(beginning, pos) - 32)
            right = min(len(g), pos + 26)
        else:
            # Phóng vào phần hình thành để khách hàng thấy được mẫu hình.
            # Chỉ lấy thông tin từ ngày bắt đầu/nhận diện đã lưu trong D3.
            left = max(0, min(beginning, pos) - 7)
            right = min(len(g), max(pos + 9, left + 20))
    else:
        left = max(0, len(g) - n)
        right = len(g)
        # Keep both selected formations visible when their D3 start dates
        # are within the latest 240 trading sessions. Never widen indefinitely.
        starts = [positions.get(str(e.get('start_date', '')))
                  for e in (event, secondary_event) if isinstance(e, dict)]
        starts = [i for i in starts if i is not None and len(g) - i <= 240]
        if starts:
            left = min(left, max(0, min(starts) - 5))

    sub = g.iloc[left:right].copy()

    if sub.empty:
        st.info("Không có nến trong khoảng thời gian được chọn.")
        return

    x = sub.trading_date.tolist()

    fig = make_subplots(
        rows=3,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.045,
        row_heights=[0.60, 0.18, 0.22],
        subplot_titles=[
            "Giá cổ phiếu – EMA – Mẫu hình",
            "RSI (14)",
            "MACD (12,26,9)"
        ]
    )

    # Nen Nhat
    fig.add_trace(
        go.Candlestick(
            x=x,
            open=sub.open,
            high=sub.high,
            low=sub.low,
            close=sub.close,
            name="Giá cổ phiếu",
            increasing_line_color="#159b83",
            decreasing_line_color="#e34f50"
        ),
        row=1, col=1
    )

    # EMA
    for col, label, color in [
        ("ema20", "EMA20", "#d49a23"),
        ("ema50", "EMA50", "#8555ba")
    ]:
        if col in sub.columns:
            fig.add_trace(
                go.Scatter(
                    x=x,
                    y=sub[col],
                    name=label,
                    mode="lines",
                    line=dict(color=color, width=1.6)
                ),
                row=1, col=1
            )

    # Pivot - chi hien nhung pivot da xac nhan
    p = piv[
        (piv.symbol == symbol) &
        (piv.confirmed_date <= x[-1]) &
        (piv.pivot_date.isin(x))
    ]

    for direction, label, color, marker in ([
        ("HIGH", "Đỉnh Pivot", "#b63d77", "triangle-down"),
        ("LOW", "Đáy Pivot", "#188c68", "triangle-up")
    ] if show_all_pivots else []):
        t = p[p.direction == direction]

        if not t.empty:
            fig.add_trace(
                go.Scatter(
                    x=t.pivot_date,
                    y=t.price,
                    mode="markers",
                    name=label,
                    marker=dict(
                        color=color,
                        symbol=marker,
                        size=5, opacity=0.50
                    )
                ),
                row=1, col=1
            )

    # RSI
    if "rsi14" in sub.columns:
        fig.add_trace(
            go.Scatter(
                x=x,
                y=sub.rsi14,
                name="RSI14",
                line=dict(color="#7160ce")
            ),
            row=2, col=1
        )

        for level in [30, 70]:
            fig.add_hline(
                y=level,
                line_dash="dot",
                line_color="#999999",
                row=2, col=1
            )

    # MACD
    for col, color, label in [
        ("macd", "#1978b1", "MACD"),
        ("macd_signal", "#de8e1a", "Signal")
    ]:
        if col in sub.columns:
            fig.add_trace(
                go.Scatter(
                    x=x,
                    y=sub[col],
                    name=label,
                    line=dict(color=color)
                ),
                row=3, col=1
            )

    if "macd_hist" in sub.columns:
        fig.add_trace(
            go.Bar(
                x=x,
                y=sub.macd_hist,
                name="MACD Histogram",
                marker_color="#9eabc1"
            ),
            row=3, col=1
        )

    # Cac duong va moc cua mau hinh
    if event is not None:
        start_date = event.get("start_date")
        available_date = event.get("available_date")
        status_date = event.get("status_date")

        if available_date in x:
            signal_price = float(
                sub.loc[
                    sub.trading_date == available_date,
                    "close"
                ].iloc[0]
            )

            fig.add_trace(
                go.Scatter(
                    x=[available_date],
                    y=[signal_price],
                    name="Ngày nhận diện",
                    mode="markers",
                    marker=dict(
                        symbol="diamond",
                        color="#e78917",
                        size=8
                    )
                ),
                row=1, col=1
            )

        if (
            start_date in positions and
            available_date in positions and
            start_date <= available_date
        ):
            fig.add_vrect(
                x0=start_date,
                x1=available_date,
                fillcolor="#e7a94b",
                opacity=0.08,
                line_width=0,
                row=1, col=1
            )

        aux = _d3_event_attrs(event)
        # Display swing structure explicitly: dots alone do not show Double Top/Bottom.
        main_swing_nodes = _draw_d3_path(
            fig, aux, event.get('pattern'), g, set(x), '#2563eb',
            f'Mẫu 1 · {ten_mau(event.get("pattern"))}',
            pivots=piv[piv.symbol == symbol], cutoff=event.get("available_date"), density=structure_density
        )
        main_neckline = _draw_neckline(
            fig, aux, event.get('pattern'), g, set(x), '#2563eb',
            f'Mẫu 1 · {ten_mau(event.get("pattern"))}'
        )
        main_boundaries = _draw_d3_boundaries(
            fig, aux, event.get('pattern'), g, set(x), '#2563eb',
            f'Mẫu 1 · {ten_mau(event.get("pattern"))}'
        )
        if event.get('pattern') not in CANDLE_CODES and not main_swing_nodes:
            st.warning('D3 chưa có ít nhất 2 điểm neo của mẫu hình chính trong cửa sổ đang xem. Không tự dựng đường giả.')

        # Các điểm cấu thành được lưu trực tiếp bởi bộ nhận diện 32 mẫu hình.
        # Không suy luận lại đỉnh/đáy trong lớp giao diện.
        anchors = aux.get('anchors', [])
        markers = []
        for pt in anchors:
            try:
                ix = int(pt.get('index', -1))
                if 0 <= ix < len(g):
                    day = str(g.at[ix, 'trading_date'])
                    if day in x:
                        markers.append((day, float(pt['price']), str(pt.get('label',''))))
            except (ValueError, TypeError, KeyError):
                continue
        if markers and not main_swing_nodes:
            fig.add_trace(go.Scatter(
                x=[a[0] for a in markers], y=[a[1] for a in markers],
                mode='markers',
                text=[a[2] for a in markers], hovertemplate='%{text}<br>%{x}<br>%{y:,.0f}<extra></extra>',
                name='Mẫu 1 · Điểm cấu thành',line=dict(color='#2563eb',width=2.5),
                marker=dict(color='#2563eb',size=5)
            ), row=1, col=1)
        # Ve trendline tu cac diem neo cua D3
        drawn = set()

        for key, label, color in [
            ("upper_points", "Kháng cự", "#2563eb"),
            ("lower_points", "Hỗ trợ", "#2563eb"),
            ("neck_points", "Đường cổ (Neckline)", "#2563eb")
        ]:
            if (key == 'neck_points' and main_neckline) or (key in ('upper_points', 'lower_points') and main_boundaries):
                drawn.add(key)
                continue
            pts = aux.get(key)

            if not isinstance(pts, list) or len(pts) != 2:
                continue

            try:
                a, ya = pts[0]
                b, yb = pts[1]

                a, b = int(a), int(b)
                ya, yb = float(ya), float(yb)

                if a == b or not (
                    0 <= a < len(g) and 0 <= b < len(g)
                ):
                    continue

                # Đường LIỀN nối các mốc đã được thuật toán D3 ghi nhận.
                # Không kéo đường ngược về đầu biểu đồ nếu D3 chưa có dữ liệu.
                first, second = sorted((a, b))
                def line_at(i):
                    return ya + (yb - ya) * (i - a) / (b - a)
                if left <= second and first < right:
                    p0, p1 = max(first,left), min(second,right-1)
                    if p0 < p1:
                        fig.add_trace(go.Scatter(
                            x=[g.at[p0,'trading_date'],g.at[p1,'trading_date']],
                            y=[line_at(p0),line_at(p1)], name=label+' · đã có',
                            mode='lines+markers',
                            line=dict(color=color,width=2.6),
                            marker=dict(size=4,color=color)
                        ),row=1,col=1)
                # Phần kéo tiếp từ điểm neo cuối đến phiên hiện tại là
                # đường NÉT ĐỨT theo cấu trúc, không phải giá thực tế.
                if second < right-1 and not history_mode:
                    fig.add_trace(go.Scatter(
                        x=[g.at[second,'trading_date'],g.at[right-1,'trading_date']],
                        y=[line_at(second),line_at(right-1)],
                        name=label+' · kéo dài tham chiếu', mode='lines',
                        line=dict(color=color,width=1.8,dash='dash'),
                        opacity=.73
                    ),row=1,col=1)
                drawn.add(key)

            except (TypeError, ValueError, IndexError):
                continue

        # Ve nguong ngang neu khong co diem neo
        for key, label, color, skip in [
            ("upper_level", "Ngưỡng trên", "#d99a24",
             {"upper_points", "neck_points"}),
            ("lower_level", "Ngưỡng dưới", "#158863",
             {"lower_points", "neck_points"})
        ]:
            value = event.get(key)

            if skip & drawn:
                continue

            if value is None or pd.isna(value):
                continue

            fig.add_trace(
                go.Scatter(
                    x=[x[0], x[-1]],
                    y=[float(value), float(value)],
                    mode="lines",
                    name=label,
                    line=dict(color=color, dash="dot")
                ),
                row=1, col=1
            )

        # MOT kịch bản theo hướng MẪU HÌNH; không vẽ đồng thời hai hướng.
        # Chỉ sử dụng ngưỡng do D3 lưu, không gán giá mục tiêu dự báo.
        pending = str(event.get('latest_status', '')).upper() in ('FORMING', 'CANDIDATE', 'BREAKOUT_WEAK')
        if show_scenarios and not history_mode and pending:
            direction = str(projection_direction or '').upper()
            if not direction:
                direction = str(d6_pattern_direction(event) or '').upper()
            if projection_conflict:
                st.info('Các yếu tố kỹ thuật hoặc mẫu hình liên quan đang mâu thuẫn: chưa vẽ đường dự phóng ưu tiên.')
            elif direction not in ('UP', 'DOWN'):
                st.info('Mẫu hình trung lập/chưa rõ hướng (ví dụ Doji): không vẽ đường dự phóng một chiều.')
            else:
                # Ưu tiên ngưỡng phù hợp hướng: UP cần vượt ngưỡng trên,
                # DOWN cần thủng ngưỡng dưới. Không tự tạo neckline mới.
                level_key = 'upper_level' if direction == 'UP' else 'lower_level'
                raw_level = event.get(level_key)
                try:
                    threshold = float(raw_level)
                    if not math.isfinite(threshold) or threshold <= 0:
                        threshold = None
                except (ValueError, TypeError):
                    threshold = None
                if threshold is None:
                    st.caption('Chưa có ngưỡng xác nhận phù hợp được D3 lưu; không vẽ đường dự phóng để tránh gây hiểu nhầm.')
                else:
                    from datetime import date as _date, timedelta as _timedelta
                    last = str(x[-1]); future_day = _date.fromisoformat(last)
                    future = []
                    while len(future) < 3:
                        future_day += _timedelta(days=1)
                        if future_day.weekday() < 5:
                            future.append(future_day.isoformat())
                    close_now = float(sub.close.iloc[-1])
                    # Kịch bản MINH HỌA: đi tới ngưỡng, rồi đi tiếp cùng hướng.
                    # Biên độ chỉ giúp nhìn thấy đường; không phải target/forecast.
                    price_range = float(sub.high.tail(35).max() - sub.low.tail(35).min())
                    illustrative_step = max(price_range * .12, close_now * .005)
                    final_level = threshold + illustrative_step * (1 if direction == 'UP' else -1)
                    # Không vẽ đường ngược hướng giá hiện tại để gọi là breakout.
                    correct_side = (direction == 'UP' and threshold >= close_now) or (direction == 'DOWN' and threshold <= close_now)
                    if not correct_side:
                        st.caption('Giá đã nằm phía bên kia ngưỡng ghi nhận. Cần kiểm tra trạng thái/breakout trước; không vẽ đường tương lai ngược chiều để áp đặt kịch bản.')
                    else:
                        projection_color = '#087c67' if direction == 'UP' else '#cd525c'
                        projection_label = 'Kịch bản mẫu hình · hướng tăng' if direction == 'UP' else 'Kịch bản mẫu hình · hướng giảm'
                        fig.add_trace(go.Scatter(
                            x=[last, future[0], future[2]],
                            y=[close_now, threshold, final_level],
                            mode='lines+markers',
                            name=projection_label + ' (minh họa)',
                            line=dict(color=projection_color, width=2.8, dash='dash'),
                            marker=dict(size=[4, 6, 7], symbol=['circle', 'diamond', 'triangle-up' if direction == 'UP' else 'triangle-down']),
                            hovertemplate='Kịch bản theo hướng mẫu hình, KHÔNG phải giá dự báo<extra></extra>'
                        ), row=1, col=1)
                        st.caption(('**Dự phóng tăng:** chỉ có ý nghĩa nếu giá vượt ngưỡng xác nhận.' if direction == 'UP' else '**Dự phóng giảm:** chỉ có ý nghĩa nếu giá thủng ngưỡng xác nhận.') + ' Nét đứt là hướng đi giả định, không phải dự báo giá hoặc lệnh giao dịch.')

        st.caption(
            f"Mẫu hình: {ten_mau(event.get('pattern'))} · "
            f"Ngày nhận diện: {available_date} · "
            f"Ngày trạng thái: {status_date}"
        )

    # Overlay explicitly selected 2nd event. Use ONLY anchors and levels stored by D3.
    # Never infer the pattern from the already plotted future OHLCV data.
    if secondary_event is not None:
        secondary_attrs = _d3_event_attrs(secondary_event)
        palette = '#f97316'  # Orange, distinct from main blue
        second_name = ten_mau(secondary_event.get('pattern'))
        anchor_list = []
        for pt in secondary_attrs.get('anchors', []):
            if not isinstance(pt, dict):
                continue
            try:
                index = int(pt.get('index', -1))
                price = float(pt['price'])
                if 0 <= index < len(g) and math.isfinite(price):
                    day = str(g.at[index, 'trading_date'])
                    if day in x:
                        anchor_list.append((index, day, price, str(pt.get('label',''))))
            except (ValueError, TypeError, KeyError):
                continue
        anchor_list.sort(key=lambda z: z[0])
        overlay_swing_nodes = _draw_d3_path(
            fig, secondary_attrs, secondary_event.get('pattern'), g, set(x),
            palette, f'Mẫu 2 · {second_name}',
            pivots=piv[piv.symbol == symbol], cutoff=secondary_event.get("available_date"), density=structure_density
        )
        overlay_neckline = _draw_neckline(
            fig, secondary_attrs, secondary_event.get('pattern'), g, set(x),
            palette, f'Mẫu 2 · {second_name}'
        )
        overlay_boundaries = _draw_d3_boundaries(
            fig, secondary_attrs, secondary_event.get('pattern'), g, set(x),
            palette, f'Mẫu 2 · {second_name}'
        )
        if anchor_list and not overlay_swing_nodes:
            # Plot anchors as markers only: D3 anchor order may not be a connected path.
            fig.add_trace(go.Scatter(
                x=[a[1] for a in anchor_list], y=[a[2] for a in anchor_list],
                text=[a[3] for a in anchor_list], textposition='bottom center',
                mode='markers', name=f'Mẫu 2 · {second_name} · mốc cấu trúc',
                marker=dict(color=palette, size=5, symbol='circle-open', line=dict(width=1))
            ), row=1, col=1)
        secondary_lines = 0
        for key, label in [('upper_points','Kháng cự'), ('lower_points','Hỗ trợ'),
                           ('neck_points','Neckline')]:
            if (key == 'neck_points' and overlay_neckline) or (key in ('upper_points','lower_points') and overlay_boundaries):
                secondary_lines += 1
                continue
            pts = secondary_attrs.get(key)
            if not isinstance(pts, list) or len(pts) != 2:
                continue
            try:
                (i0, y0), (i1, y1) = pts
                i0, i1 = int(i0), int(i1)
                y0, y1 = float(y0), float(y1)
                if i0 == i1 or not (0 <= i0 < len(g) and 0 <= i1 < len(g)):
                    continue
                lo, hi = sorted((i0,i1))
                left_index, right_index = max(left,lo), min(right-1,hi)
                if left_index >= right_index:
                    continue
                def interpolated(index):
                    return y0+(y1-y0)*(index-i0)/(i1-i0)
                fig.add_trace(go.Scatter(
                    x=[g.at[left_index,'trading_date'],g.at[right_index,'trading_date']],
                    y=[interpolated(left_index),interpolated(right_index)],
                    mode='lines', name=f'Mẫu 2 · {second_name} · {label}',
                    line=dict(color=palette, width=3),
                ), row=1, col=1)
                secondary_lines += 1
            except (ValueError, TypeError, KeyError, IndexError):
                continue
        second_day = str(secondary_event.get('available_date', ''))
        if second_day in x:
            fig.add_trace(go.Scatter(
                x=[second_day], y=[float(sub.loc[sub.trading_date == second_day, 'close'].iloc[0])],
                mode='markers', name=f'Mẫu 2 · {second_name} · ngày nhận diện',
                marker=dict(color=palette, symbol='diamond-open', size=8, line=dict(width=1.5))
            ), row=1, col=1)
        st.caption(f'🔵 Mẫu 1: {ten_mau(event.get("pattern")) if event else "—"} · '
                   f'🟠 Mẫu 2: {second_name}. Chỉ vẽ mốc/đường đã lưu trong D3; '
                   'cùng xuất hiện không chứng minh hai mẫu hình độc lập hoặc chính xác.')
        if not anchor_list and not secondary_lines and not overlay_swing_nodes:
            st.warning('D3 chưa lưu đủ điểm neo/đường cấu trúc cho mẫu thứ hai, hoặc các điểm nằm ngoài vùng biểu đồ. '
                       'Chỉ đánh dấu ngày nhận diện; không dựng đường giá giả.')

    fig.update_layout(
        height=800,
        hovermode="x unified",
        xaxis_rangeslider_visible=False,
        margin=dict(l=20, r=20, t=55, b=20),
        legend=dict(orientation="h", y=-0.10)
    )

    # Font biểu đồ đủ lớn để đọc trên desktop (không sửa dữ liệu giá).
    fig.update_layout(font=dict(size=14), title_font=dict(size=17),
                      legend=dict(orientation="h", y=-0.10, font=dict(size=13)))
    fig.update_xaxes(tickfont=dict(size=12), title_font=dict(size=14))
    fig.update_yaxes(tickfont=dict(size=12), title_font=dict(size=14))

    # Truc X theo phien, khong de khoang trong cuoi tuan
    fig.update_xaxes(type="category", tickangle=-25, nticks=13)
    if history_mode and event is not None and not history_wide:
        # Co giãn mức giá theo đoạn mẫu hình được chọn thay vì nhiều tháng giá.
        lo = float(sub.low.min())
        hi = float(sub.high.max())
        if math.isfinite(lo) and math.isfinite(hi) and hi > lo:
            pad = (hi-lo)*.12
            fig.update_yaxes(range=[lo-pad, hi+pad], row=1, col=1)

    st.plotly_chart(fig, width="stretch")


# =========================
# 4. SMART RADAR
# =========================

if page == "Tổng quan":
    st.markdown('<div class="ss-section">Bạn muốn làm gì hôm nay?</div>', unsafe_allow_html=True)
    st.caption('Chọn một chức năng bên dưới. Nếu chưa quen với các thuật ngữ, hãy bắt đầu từ Hướng dẫn.')
    feature_cards = [
        ('01', '◎', 'Smart Radar', 'Tìm cơ hội đang được theo dõi', 'Xem cổ phiếu có mẫu hình mới xuất hiện, đang hình thành hay chờ xác nhận.'),
        ('02', '⌁', 'Chart Analyzer', 'Kiểm tra biểu đồ trước khi đánh giá', 'Chọn chế độ tín hiệu hiện tại hoặc xem mẫu hình từng xảy ra trong lịch sử.'),
        ('03', '▱', 'Pattern Academy', 'Học mẫu hình và cách hiểu', 'Học Doji, Hai đáy, Sao Mai… và biết khi nào dấu hiệu có ý nghĩa.'),
        ('04', '◈', 'Trade Lab', 'Xem kết quả mô phỏng quá khứ', 'Thử cách đặt điểm vào, cắt lỗ và chốt lời bằng dữ liệu lịch sử.'),
        ('05', '⌁', 'Kịch bản giá', 'Hiểu các điều kiện giá', 'Theo dõi vùng hỗ trợ/kháng cự, điều kiện xác nhận và vô hiệu.'),
        ('06', '▣', 'Giao dịch ảo', 'Luyện tập với 100 triệu tiền ảo', 'Đặt lệnh cho phiên sau, kiểm tra phí, rủi ro và kết quả thực hành.'),
        ('07', '✎', 'Học từ đầu', 'Học từng bước', '7 bài ngắn và câu hỏi kiểm tra cho người mới.'),
        ('08', '♧', 'Giải thích thị trường', 'Hiểu điều biểu đồ đang cho thấy', 'Giải thích dữ liệu và giới hạn của các tín hiệu.'),
    ]
    cols = st.columns(2, gap='medium')
    for index, (n, ico, name, title, desc) in enumerate(feature_cards):
        with cols[index % 2]:
            with st.container(border=True):
                st.markdown(f'<div class="ss-feature-number">{n} &nbsp; {ico}</div><div class="ss-feature-title">{title}</div><div class="ss-feature-subtitle">{desc}</div>', unsafe_allow_html=True)
                st.button(f'Mở {name}  →', key=f'home_open_{index}', on_click=chuyen_trang, args=(name,), type='primary' if index == 0 else 'secondary', use_container_width=True)
    st.markdown('<div class="ss-section">Nếu là lần đầu sử dụng</div>', unsafe_allow_html=True)
    with st.container(border=True):
        x, y = st.columns([3, 1])
        with x:
            st.markdown('**Bắt đầu:** Học từ đầu → Thư viện 32 mẫu hình → Smart Radar → Chart Analyzer → Kịch bản giá → Giao dịch ảo. **Trade Lab** dành cho việc kiểm tra thống kê chiến lược, không phải sổ lệnh tiền ảo.')
            st.caption('Ví dụ: Sao Mai và Hai đáy cùng xuất hiện có thể hỗ trợ cùng kịch bản, nhưng Hai đáy đang chờ xác nhận thì chưa thể coi là đã phá neckline.')
        with y:
            st.button('Xem hướng dẫn cho người mới →', key='home_guide', on_click=chuyen_trang, args=('Hướng dẫn',), use_container_width=True)
    st.markdown('<div class="ss-section">Thông tin thị trường đang theo dõi</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.metric('Cổ phiếu đang theo dõi', f'{len(symbols)} mã')
    c2.metric('Dấu hiệu mẫu hình đã lưu', f'{len(events):,}')
    c3.metric('Dấu hiệu trong lần quét gần nhất', f'{len(diem_d6):,}' if not diem_d6.empty else 'Chưa có')
    st.caption('Số mẫu hình lịch sử là tổng số lần xuất hiện, không phải số lượng khuyến nghị giao dịch. Từng mã có thể có nhiều dấu hiệu khác nhau.')
    st.info('SmartSignal là công cụ nghiên cứu và học phân tích kỹ thuật, không kết nối đặt lệnh mua bán và không đảm bảo dự báo đúng hướng giá.')

elif page == "Smart Radar":

    st.markdown('<div class="ss-section">Các dấu hiệu đang được theo dõi</div>', unsafe_allow_html=True)
    st.info("**Cách dùng:** Chọn mã hoặc giữ Tất cả → lọc trạng thái → bấm vào sự kiện quan tâm → xem lý do hệ thống đánh giá → mở Chart Analyzer để kiểm tra biểu đồ. **CHỜ** nghĩa là chưa đủ điều kiện theo quy tắc; không có nghĩa giá sẽ đi ngang.")

    a, b, c, d = st.columns(4)

    symbol_filter = a.selectbox(
        "Mã cổ phiếu",
        ["Tất cả"] + symbols
    )

    family_filter = b.selectbox(
        "Nhóm mẫu hình",
        ["Tất cả", "Đảo chiều", "Tiếp diễn", "Lưỡng tính"]
    )

    duration_filter = c.selectbox(
        "Thời hạn",
        ["Tất cả"] + list(DURATION.keys()),
        format_func=lambda x: DURATION.get(x, x)
    )

    state_filter = d.multiselect(
        "Trạng thái",
        ["FORMING", "CANDIDATE", "CONFIRMED", "INVALIDATED"],
        default=["FORMING", "CANDIDATE", "CONFIRMED"],
        format_func=ten_trang_thai
    )

    a, b, c, d = st.columns(4)

    pattern_filter = a.selectbox(
        "Loại mẫu hình",
        ["Tất cả"] + sorted(events.pattern.unique()),
        format_func=lambda x: (
            "Tất cả" if x == "Tất cả" else ten_mau(x)
        )
    )

    rsi_filter = b.selectbox(
        "Phân kỳ RSI",
        ["Tất cả", "Có", "Tăng", "Giảm", "Không"]
    )

    macd_filter = c.selectbox(
        "Phân kỳ MACD",
        ["Tất cả", "Có", "Tăng", "Giảm", "Không"]
    )

    include_invalid = d.checkbox(
        "Hiện mẫu mất hiệu lực",
        value=False
    )
    decision_filter = st.selectbox(
        "Kết luận của hệ thống",
        ["Tất cả", "MUA", "BAN", "CHO"],
        format_func=lambda x: "Tất cả" if x == "Tất cả" else DECISION_VN[x]
    )

    lookback = st.slider(
        "Cửa sổ quét (phiên)",
        5, 80, 20, 5
    )

    confirm_days = st.slider(
        "Vừa xác nhận trong số phiên",
        1, 20, 5
    )

    try:
        radar = build_radar(
            bars, piv, div, events, hist, academy, latest,
            watch=lookback,
            confirm=confirm_days,
            show_invalid=include_invalid
        )
    except Exception as ex:
        st.error(f"Lỗi quét Radar: {ex}")
        st.stop()

    if not radar.empty:
        if symbol_filter != "Tất cả":
            radar = radar[radar.symbol == symbol_filter]

        if family_filter != "Tất cả":
            radar = radar[radar.family == family_filter]

        if duration_filter != "Tất cả":
            radar = radar[
                radar.duration_group == duration_filter
            ]

        if pattern_filter != "Tất cả":
            radar = radar[
                radar.pattern == pattern_filter
            ]

        radar = radar[
            radar.latest_status.isin(state_filter)
        ]

        for value, col in [
            (rsi_filter, "rsi_divergence"),
            (macd_filter, "macd_divergence")
        ]:
            if value == "Có":
                radar = radar[radar[col] != "Không"]
            elif value != "Tất cả":
                radar = radar[radar[col] == value]

    # Ghep diem dung event_id. Tuyet doi khong ghep theo ma co phieu
    # vi mot ma co the co nhieu mau hinh voi diem khac nhau.
    if not radar.empty:
        if not diem_d6.empty:
            score_cols = ['event_id', 'bull_score', 'bear_score', 'decision', 'asof_date']
            score_cols += [x for x in ['confluence_status','confluence_bonus_bull','confluence_bonus_bear'] if x in diem_d6.columns]
            radar = radar.merge(diem_d6[score_cols], on='event_id', how='left', validate='one_to_one')
            mismatch = radar['asof_date'].notna() & radar['asof_date'].ne(latest)
            stale_cols = [c for c in ['bull_score','bear_score','decision','confluence_status','confluence_bonus_bull','confluence_bonus_bear'] if c in radar.columns]
            radar.loc[mismatch, stale_cols] = None
        else:
            radar['bull_score'] = None
            radar['bear_score'] = None
            radar['decision'] = None
            radar['confluence_status'] = None
            radar['confluence_bonus_bull'] = None
            radar['confluence_bonus_bear'] = None
        if decision_filter != 'Tất cả':
            radar = radar[radar.decision == decision_filter].copy()

    if not radar.empty:
        radar = xep_uu_tien_mau_hinh(radar, score_lookup, bars)
    st.write(f"**Tìm thấy {len(radar):,} tín hiệu.**")
    st.caption('Mặc định xếp theo **mức ưu tiên kiểm chứng**: Cao → Trung bình → Thấp. Đây là thứ tự dựa trên trạng thái, độ mới và sự đồng thuận chỉ báo, **không phải xác suất thắng hay kết quả kiểm định thực nghiệm**.')

    if radar.empty:
        st.info("Không có tín hiệu phù hợp với bộ lọc.")
    else:
        # Radar continues to show every event separately; peer relationships
        # belong to each D6 event and must not be joined on symbol alone.
        st.caption('Đồng thuận mẫu hình: đánh giá các sự kiện khác nhóm trên cùng mã trong tối đa 5 phiên. Điểm và nhãn được gắn với đúng từng sự kiện.')
        table = radar[[
            "symbol", "name_vn", "family",
            "status_vn", "available_date",
            "status_date", "duration_vn",
            "rsi_divergence", "macd_divergence",
            "bull_score", "bear_score", "decision",
            "is_provisional"
        ]].copy()

        table.columns = [
            "Mã", "Mẫu hình", "Nhóm",
            "Trạng thái", "Ngày nhận diện",
            "Ngày trạng thái", "Thời hạn",
            "Phân kỳ RSI", "Phân kỳ MACD",
            "Điểm tăng", "Điểm giảm", "MUA/BÁN/CHỜ",
            "Ứng viên sơ bộ"
        ]

        if 'confluence_status' in radar.columns:
            table['Kết hợp mẫu hình'] = radar['confluence_status'].fillna('Chưa có').to_numpy()
        if 'confluence_bonus_bull' in radar.columns:
            table['+ Đồng thuận tăng'] = radar['confluence_bonus_bull'].fillna(0).to_numpy()
        if 'confluence_bonus_bear' in radar.columns:
            table['+ Đồng thuận giảm'] = radar['confluence_bonus_bear'].fillna(0).to_numpy()
        # Nhãn diễn giải bổ sung: không làm thay đổi quyết định D6 đã kiểm toán.
        table.insert(11, 'Góc nhìn theo dõi', [
            goc_nhin_d6(score_lookup.get(str(eid)))[0]
            for eid in radar['event_id'].tolist()
        ])
        table.insert(3, 'Mức ưu tiên', radar['uu_tien_mau_hinh'].to_numpy())
        table['Lý do xếp hạng'] = radar['uu_tien_ly_do'].to_numpy()
        table['MUA/BÁN/CHỜ'] = table['MUA/BÁN/CHỜ'].map(
            lambda x: DECISION_VN.get(x, 'Chưa chấm') if pd.notna(x) else 'Chưa chấm'
        )
        st.dataframe(
            table,
            hide_index=True,
            width="stretch"
        )

        choices = radar.to_dict("records")

        event_pos = st.selectbox(
            "Chọn mẫu hình để phân tích",
            list(range(len(choices))),
            format_func=lambda i: (
                f"{choices[i]['symbol']} · "
                f"{ten_mau(choices[i]['pattern'])} · "
                f"{ten_trang_thai(choices[i]['latest_status'])} · "
                f"{choices[i]['status_date']}"
            )
        )

        selected_event = choices[event_pos]
        st.caption(f"**Ưu tiên kiểm chứng: {selected_event['uu_tien_mau_hinh']}** · {selected_event['uu_tien_ly_do']}")
        hien_chi_tiet_diem(selected_event['event_id'], score_lookup)

        st.button(
            "Xem trong Chart Analyzer",
            type="primary",
            on_click=chuyen_trang,
            args=(
                "Chart Analyzer",
                selected_event["symbol"],
                selected_event
            )
        )

    st.caption(
        "FORMING là ứng viên sơ bộ; CONFIRMED là trạng thái "
        "xác nhận kỹ thuật, không đồng nghĩa giao dịch thành công."
    )


# =========================
# 5. CHART ANALYZER
# =========================

elif page == "Chart Analyzer":
    st.markdown('<div class="ss-section">⌁ Chart Analyzer — Phân tích biểu đồ</div>', unsafe_allow_html=True)
    st.caption("Tách biệt dữ liệu **gần nhất** và **lịch sử**. Đừng coi mẫu hình quá khứ là tín hiệu MUA/BÁN hiện tại.")
    if 'chart_mode_d5' not in st.session_state:
        st.session_state.chart_mode_d5 = 'Tín hiệu hiện tại'
    mode = st.radio(
        'Chế độ xem', ['Tín hiệu hiện tại', 'Lịch sử mẫu hình'],
        horizontal=True, key='chart_mode_d5',
        help='Tín hiệu hiện tại: quét trên dữ liệu gần nhất. Lịch sử: xem lại mẫu hình đã từng xuất hiện.'
    )
    if mode == 'Tín hiệu hiện tại':
        st.markdown('<div class="ss-mode-current"><strong>◉ TÍN HIỆU HIỆN TẠI</strong><p>Đang quan sát mẫu hình mới trong cửa sổ quét gần nhất. Chọn mã và sự kiện để xem mức độ hỗ trợ của các dấu hiệu, điều kiện xác nhận và biểu đồ gần nhất.</p></div>', unsafe_allow_html=True)
        if not ind.empty and str(ind.trading_date.max()) < latest:
            st.error('Nến giá đã mới hơn chỉ báo D2. Hãy chạy pipeline D2–D8 trước khi dùng tín hiệu hiện tại.')
        c_symbol, c_window, c_confirm = st.columns([2, 1, 1])
        defsym = st.session_state.get('chart_symbol_d5') or st.session_state.get('active_symbol_d5')
        if defsym not in symbols:
            defsym = symbols[0]
        sym = c_symbol.selectbox('Mã cổ phiếu', symbols, index=symbols.index(defsym), key='chart_current_symbol')
        watch = c_window.selectbox('Quét trong (phiên)', [10, 20, 40, 60, 80], index=1, key='chart_live_window')
        confirm = c_confirm.selectbox('Vừa xác nhận trong (phiên)', [3, 5, 10, 20], index=1, key='chart_live_confirm')
        try:
            live = build_radar(bars, piv, div, events, hist, academy, latest, watch=watch, confirm=confirm, show_invalid=False)
            live = live[live.symbol == sym].copy() if not live.empty else live
        except Exception as exc:
            live = pd.DataFrame()
            st.error(f'Không tải được Radar hiện tại: {exc}')
        active = st.session_state.get('active_event_d5')
        chosen = None
        if live.empty:
            st.info(f'Không có mẫu hình Radar gần nhất của {sym} trong {watch} phiên. Có thể vẫn xem biểu đồ nến và chỉ báo hiện tại bên dưới.')
        else:
            all_live = live.copy()  # For S7+S8 overlay even when primary group is filtered.
            live_group = st.radio('Chọn loại tín hiệu để xem',
                ['Tất cả', 'Nến Nhật (S7)', 'Mẫu hình giá (S8)'],
                horizontal=True, key='chart_live_group')
            if live_group != 'Tất cả':
                is_candle = live.pattern.astype(str).isin(CANDLE_CODES)
                live = live[is_candle if live_group == 'Nến Nhật (S7)' else ~is_candle].copy()
            if live.empty:
                st.info('Không có mẫu hình thuộc nhóm này trong cửa sổ quét. Hãy chọn nhóm khác.')
                st.stop()
            live = xep_uu_tien_mau_hinh(live, score_lookup, bars) if not live.empty else live
            rows = live.to_dict('records')
            lookup = {str(x['event_id']): x for x in rows}
            ids = list(lookup)
            desired = str(active.get('event_id')) if isinstance(active, dict) and active.get('symbol') == sym else None
            if st.session_state.get('chart_live_event_id') not in ids or (desired in ids and st.session_state.get('chart_last_jump') != desired):
                st.session_state['chart_live_event_id'] = desired if desired in ids else ids[0]
                st.session_state['chart_last_jump'] = desired
            picked = st.selectbox('Mẫu hình đang theo dõi', ids, key='chart_live_event_id',
                format_func=lambda x: f"[{lookup[x]['uu_tien_mau_hinh']}] {ten_mau(lookup[x]['pattern'])} · {ten_trang_thai(lookup[x]['latest_status'])} · {lookup[x]['status_date']}")
            chosen = lookup[picked]
            st.caption(f"**Mức ưu tiên kiểm chứng: {chosen['uu_tien_mau_hinh']}** · {chosen['uu_tien_ly_do']}")
            matched = events[events.event_id.astype(str) == picked]
            if not matched.empty:
                chosen = {**matched.iloc[0].to_dict(), **chosen}
            status = str(chosen.get('latest_status', ''))
            live_score = score_lookup.get(str(chosen.get('event_id')))
            if live_score:
                view, note = goc_nhin_d6(live_score)
                st.info(f'**Góc nhìn theo dõi: {view}** · D6 chính thức: **{DECISION_VN.get(live_score.get("decision"), "CHỜ")}**. {note}')
            st.write(f"**{ten_mau(chosen['pattern'])}** · **{ten_trang_thai(status)}** · Cập nhật đến **{latest}**")
            if status == 'FORMING':
                st.warning('Mẫu hình còn đang hình thành, chưa có xác nhận kỹ thuật. Không xem đây là lệnh giao dịch.')
            elif status == 'CANDIDATE':
                st.info('Mẫu hình là ứng viên; cần quan sát thêm ngưỡng phá vỡ, nến đóng cửa và khối lượng trước khi xác nhận.')
            elif status == 'CONFIRMED':
                st.success('Mẫu hình vừa được xác nhận theo thuật toán; vẫn phải đánh giá xu hướng, rủi ro và điểm D6.')
        if chosen is not None:
            current_score = score_lookup.get(str(chosen.get('event_id')))
            st.markdown('<div class="ss-section">Mối liên hệ với mẫu hình khác</div>', unsafe_allow_html=True)
            if current_score:
                hien_dong_thuan_d6(current_score,compact=True)
            else:
                st.info('Chưa có điểm D6 đồng thuận cho sự kiện này trong lần quét gốc. Không tự ghép tín hiệu chưa được chấm.')
        auxiliary = None
        if chosen is not None and not live.empty:
            # Compare ONLY recent Radar events, not older hindsight examples.
            candidates = []
            for r in all_live.to_dict('records'):
                found = events[events.event_id.astype(str) == str(r.get('event_id'))]
                candidates.append({**(found.iloc[0].to_dict() if not found.empty else {}), **r})
            st.markdown('#### So sánh hai mẫu hình trên cùng biểu đồ')
            auxiliary = _select_comparison(chosen, candidates, sym, 'chart_live_compare')
            st.markdown('**Kiến thức mẫu hình đang chọn**')
            _show_pattern_knowledge(chosen, historical=False)
            if auxiliary:
                _show_pattern_knowledge(auxiliary, historical=False,
                                        title=f'📙 Kiến thức mẫu hình thứ hai: {ten_mau(auxiliary["pattern"])}')
        # Đọc kết quả D6 và lời giải thích TRƯỚC, rồi mới kiểm chứng bằng biểu đồ.
        if chosen is not None:
            st.markdown('<div class="ss-section">Đánh giá tín hiệu & giải thích điểm</div>', unsafe_allow_html=True)
            hien_chi_tiet_diem(chosen.get('event_id'), score_lookup)
        st.markdown('<div class="ss-section">Biểu đồ kiểm chứng mẫu hình</div>', unsafe_allow_html=True)
        st.caption('**Nét trắng viền xanh/cam:** nối mốc D3 và thêm nhịp pivot đã xác nhận trong vùng mẫu hình. A–B–C là mốc chính; chấm nhỏ là pivot bổ trợ. Không dùng dữ liệu tương lai.')
        n_col, scenario_col, pivot_col, density_col = st.columns([2.3, 1.8, 1.5, 2.2])
        n = n_col.slider('Số phiên biểu đồ gần nhất', 40, 240, 110, 10, key='chart_live_bars')
        show_scenarios = scenario_col.checkbox('Hiện hướng dự phóng của mẫu hình (nét đứt)', value=True, key='chart_scenarios')
        show_pivots = pivot_col.checkbox('Pivot ngoài mẫu', value=False, key='chart_live_pivots')
        density_live = density_col.selectbox('Chi tiết đường nối', ['Rõ cấu trúc','Nhiều nhịp','Chỉ điểm chính'], key='chart_live_density')
        active_score = score_lookup.get(str(chosen.get('event_id'))) if chosen is not None else None
        current_direction = (active_score or {}).get('pattern_direction')
        current_conflict = bool(active_score and (str(active_score.get('confluence_status', '')).upper() in ('MÂU THUẪN', 'MAU THUAN', 'CONFLICT') or goc_nhin_d6(active_score)[0] == 'Tín hiệu trái chiều'))
        ve_bieu_do(sym, event=chosen, history_mode=False, n=n, show_scenarios=show_scenarios, projection_direction=current_direction, projection_conflict=current_conflict, secondary_event=auxiliary, show_all_pivots=show_pivots, structure_density=density_live)
        st.caption('Góc nhìn theo dõi là nhãn giải thích từ chênh lệch điểm, không phải khuyến nghị giao dịch. Đường nét đứt chỉ minh họa hướng kỳ vọng theo mẫu hình, không phải dự báo giá.')

    else:
        st.markdown('<div class="ss-mode-history"><strong>◷ TRA CỨU MẪU HÌNH LỊCH SỬ</strong><p>Tìm ví dụ nến Nhật hoặc mô hình giá, xem cấu trúc được ghi nhận trên biểu đồ và hiểu vì sao mẫu hình thành công hay thất bại. Các nhãn đánh giá được xác định sau sự kiện.</p></div>', unsafe_allow_html=True)
        st.markdown('**1. Tìm mẫu hình muốn xem**')
        h1, h2 = st.columns([1, 2])
        preferred = st.session_state.get('active_symbol_d5')
        sym = h1.selectbox('Mã cổ phiếu', symbols,
                           index=symbols.index(preferred) if preferred in symbols else 0,
                           key='chart_history_symbol')
        query = h2.text_input('Tìm kiếm tên mẫu hình / nến',
                              placeholder='Ví dụ: Doji, Sao Mai, Hai đáy, tam giác, HAMMER...',
                              key='history_pattern_search')
        historical = events[events.symbol == sym].copy()
        historical['event_day'] = historical['available_date'].astype(str)
        historical['nhom_nguoi_dung'] = historical['pattern'].map(nhom_mau_hinh)
        group = st.radio('Nhóm mẫu hình',
                         ['Tất cả', 'Mẫu hình nến (S7)', 'Mẫu hình giá (S8)'],
                         horizontal=True, key='history_pattern_group')
        if group != 'Tất cả':
            historical = historical[historical['nhom_nguoi_dung'] == group]
        if query.strip():
            historical = historical[historical['pattern'].map(
                lambda p: tim_mau_hinh(ten_mau(p) + ' ' + str(p), query))]
        p1,p2,p3=st.columns([1.3,1,1.2])
        kinds = sorted(historical.pattern.dropna().unique(), key=ten_mau)
        kind = p1.selectbox('Tên mẫu hình', ['Tất cả'] + kinds,
                            format_func=lambda x: x if x=='Tất cả' else ten_mau(x),
                            key='chart_history_kind')
        if kind != 'Tất cả':
            historical = historical[historical.pattern == kind]
        status_options = ['Tất cả'] + sorted(historical.latest_status.dropna().unique())
        status_choice = p2.selectbox('Trạng thái ghi nhận', status_options,
                                     format_func=lambda x: x if x=='Tất cả' else ten_trang_thai(x),
                                     key='chart_history_status')
        if status_choice != 'Tất cả':
            historical = historical[historical.latest_status == status_choice]
        sort_choice = p3.selectbox('Sắp xếp',
            ['Ưu tiên kiểm chứng', 'Gần đây nhất', 'Cũ nhất'],
            key='chart_history_sort')
        if not historical.empty:
            priorities = historical.apply(muc_uu_tien_lich_su, axis=1)
            historical['priority_value'] = priorities.map(lambda t:t[0])
            historical['priority_label'] = priorities.map(lambda t:t[1])
            if sort_choice == 'Ưu tiên kiểm chứng':
                historical = historical.sort_values(['priority_value','event_day'],
                                                    ascending=[False,False])
            else:
                historical = historical.sort_values('event_day',
                                                    ascending=sort_choice == 'Cũ nhất')
        st.caption(f'Có **{len(historical):,}** ví dụ phù hợp của **{sym}**. Ưu tiên kiểm chứng là mức độ đầy đủ của thông tin cấu trúc, **không phải xác suất giao dịch thành công**.')
        if historical.empty:
            st.info('Chưa tìm thấy mẫu hình phù hợp. Hãy thử từ khóa khác hoặc chọn Tất cả.')
        else:
            choices = historical.to_dict('records')
            item_map = {str(e['event_id']): e for e in choices}
            ids = list(item_map)
            if st.session_state.get('chart_history_selected') not in ids:
                st.session_state['chart_history_selected'] = ids[0]
            st.markdown('**2. Chọn lần xuất hiện cụ thể**')
            chosen_id = st.selectbox('Ví dụ lịch sử', ids, key='chart_history_selected',
                format_func=lambda eid: (f"[{item_map[eid]['priority_label']}] "
                    f"{ten_mau(item_map[eid]['pattern'])} · {item_map[eid]['event_day']} · "
                    f"{ten_trang_thai(item_map[eid]['latest_status'])}"))
            chosen = item_map[chosen_id]
            st.markdown(f"### {sym} · {ten_mau(chosen['pattern'])}")
            st.caption(f"Nhóm: {nhom_mau_hinh(chosen['pattern'])} · Ngày bắt đầu: {chosen.get('start_date', '—')} · Ngày nhận diện: {chosen['event_day']} · Trạng thái: {ten_trang_thai(chosen.get('latest_status'))}")
            st.info(f"**Ưu tiên xem lại: {chosen['priority_label']}** · Dựa trên trạng thái ghi nhận và thông tin điểm/đường cấu trúc được lưu. Không dùng lợi suất tương lai để xếp hạng.")
            st.markdown('**3. Kiến thức mẫu hình & chọn so sánh**')
            _show_pattern_knowledge(chosen, historical=True)
            # Compare against all historical D3 events of same stock, within 20 sessions.
            historical_candidates = events[events.symbol == sym].to_dict('records')
            auxiliary_history = _select_comparison(chosen, historical_candidates, sym,
                                                   'chart_history_compare')
            if auxiliary_history:
                _show_pattern_knowledge(auxiliary_history, historical=True,
                    title=f'📙 Kiến thức mẫu hình thứ hai: {ten_mau(auxiliary_history["pattern"])}')
            # Kết quả hồi cứu xuất hiện TRƯỚC biểu đồ, gắn nhãn rõ ràng.
            st.markdown('**4. Kết quả và giải thích lịch sử**')
            if isinstance(chosen.get('note'), str) and chosen['note'].strip():
                with st.expander('Điều kiện mà thuật toán ghi nhận', expanded=True):
                    st.write(chosen['note'])
            try:
                matched_a = academy[academy.event_id.astype(str) == chosen_id]
                if not matched_a.empty:
                    ea = matched_a.iloc[0]
                    if 'outcome_20' in ea:
                        st.info(f"**Kết quả hồi cứu: {ten_ket_qua(ea['outcome_20'])}.** Đây là đánh giá từ dữ liệu sau sự kiện (D4), không phải điểm D6 hoặc tín hiệu có sẵn tại ngày nhận diện.")
            except (KeyError, AttributeError):
                pass
            st.markdown('**5. Nhìn rõ cấu trúc mẫu hình trên biểu đồ**')
            st.caption('Đường trắng nối cả mốc D3 và các pivot phụ đã xác nhận trong quá trình hình thành mẫu. Chọn độ chi tiết để nhìn rõ nhiều nhịp giá, không ép đường cho đẹp.')
            density_history = st.selectbox('Mức chi tiết đường nối', ['Rõ cấu trúc','Nhiều nhịp','Chỉ điểm chính'], key='history_density')
            history_pivots = st.checkbox('Hiện thêm pivot toàn biểu đồ (ngoài vùng mẫu)', value=False, key='history_all_pivots')
            history_wide = st.toggle('Xem rộng hơn để thấy bối cảnh trước và sau mẫu hình',
                                      value=False, key='history_chart_wide')
            st.caption('Mặc định phóng vào giai đoạn hình thành, tô vùng nhận diện, đánh dấu điểm D3 và các đường cấu trúc nếu được lưu. Bật Xem rộng hơn để thấy xu hướng trước/sau; nến sau ngày nhận diện chỉ dùng để hồi cứu.')
            with st.container(border=True):
                ve_bieu_do(sym, event=chosen, history_mode=True,
                           n=110, history_wide=history_wide, secondary_event=auxiliary_history, show_all_pivots=history_pivots, structure_density=density_history)
            st.button('Xem trong Pattern Academy →', type='secondary', key='history_to_academy',
                      on_click=chuyen_trang, args=('Pattern Academy', sym, chosen))
        st.caption('Bài học dựa trên các mẫu hình nến và giá; một số ngưỡng nhận diện là quy tắc nghiên cứu của hệ thống. Giá điều chỉnh SSI chưa được xác minh đầy đủ.')


# =========================
# THƯ VIỆN KIẾN THỨC ĐỘC LẬP VỚI KẾT QUẢ NHẬN DIỆN
# =========================
elif page == "Khám phá mẫu hình giá":
    render_s8_expansion(DB)

elif page == "Thư viện kiến thức":
    st.markdown('<div class="ss-guide-head"><h2>Thư viện kiến thức 32 mẫu hình</h2><p>13 mẫu nến Nhật (S7) và 19 mẫu hình giá (S8). Xem lý thuyết trước khi lựa chọn cổ phiếu; không yêu cầu mẫu hình phải xuất hiện trong dữ liệu.</p></div>', unsafe_allow_html=True)
    col_query, col_kind = st.columns([2, 1])
    library_query = col_query.text_input('Tìm mẫu hình theo tên tiếng Việt hoặc mã tiếng Anh', placeholder='Doji, Hai đáy, Tam giác giảm, Engulfing…', key='library_search')
    library_kind = col_kind.selectbox('Nhóm mẫu hình', ['Tất cả', 'Nến Nhật (S7) — 13 mẫu', 'Mẫu hình giá (S8) — 19 mẫu'], key='library_kind')
    all_codes = [code for code in TERMS if code in PATTERN_GUIDES]
    if library_kind.startswith('Nến Nhật'):
        all_codes = [code for code in all_codes if code in CANDLE_CODES]
    elif library_kind.startswith('Mẫu hình giá'):
        all_codes = [code for code in all_codes if code not in CANDLE_CODES]
    if library_query.strip():
        all_codes = [code for code in all_codes if tim_mau_hinh(ten_mau(code) + ' ' + code, library_query)]
    all_codes = sorted(all_codes, key=lambda code: ten_mau(code))
    st.caption(f'Tìm thấy {len(all_codes)} mẫu hình. Đây là thư viện lý thuyết, không phải số tín hiệu vừa phát hiện.')
    if not all_codes:
        st.info('Không có mẫu hình trùng từ khóa. Thử bỏ dấu hoặc tìm bằng tên tiếng Anh.')
    else:
        selected_code = st.selectbox('Chọn mẫu hình muốn học', all_codes,
                                    format_func=lambda code: f'{ten_mau(code)} · {"Nến Nhật" if code in CANDLE_CODES else "Mẫu hình giá"}',
                                    key='library_select')
        guide = PATTERN_GUIDES[selected_code]
        st.markdown(f'<div class="ss-section">{ten_mau(selected_code)}</div>', unsafe_allow_html=True)
        st.info(f'**Đặc tính:** {guide["orientation"]} · **Nhóm:** {nhom_mau_hinh(selected_code)}')
        with st.container(border=True):
            display_pattern_guide(st, selected_code, guide, historical=True)
        st.caption('Tài liệu tham khảo: slide S7/S8 và các tài liệu người dùng cung cấp. Ngưỡng định lượng trong D3 là quy tắc thử nghiệm của SmartSignal, không phải xác suất thành công.')
        st.button('Xem ví dụ lịch sử trong Pattern Academy →', key='library_to_academy',
                  on_click=chuyen_trang, args=('Pattern Academy',))

# =========================
# 6. PATTERN ACADEMY
# =========================

elif page == "Pattern Academy":

    st.subheader("Pattern Academy – Thư viện mẫu hình lịch sử")

    if academy.empty:
        st.error("Chưa có dữ liệu D4 trong academy_evaluations.")
        st.stop()

    a = academy.copy()

    if not {"duration_group", "duration_sessions"} <= set(a.columns):
        st.error("Thiếu dữ liệu phân nhóm thời hạn D4.")
        st.stop()

    a["name_vn"] = a.pattern.map(ten_mau)
    a["status_vn"] = a.latest_status.map(ten_trang_thai)
    a["outcome_vn"] = a.outcome_20.map(ten_ket_qua)
    a["outcome_group_vn"] = a.outcome_20.map(nhom_ket_qua)
    a['nhom_nguoi_dung'] = a.pattern.map(nhom_mau_hinh)
    st.markdown('**Tìm ví dụ nến hoặc mẫu hình giá**')
    ac1, ac2 = st.columns([1.5,1])
    academy_query = ac1.text_input('Tìm tên mẫu hình / nến',
         placeholder='Ví dụ: Doji, Harami, Tam giác, Hai đáy...',
         key='academy_pattern_search')
    academy_group = ac2.selectbox('Nhóm kiến thức',
        ['Tất cả','Mẫu hình nến (S7)','Mẫu hình giá (S8)'],
        key='academy_pattern_group')
    if academy_group != 'Tất cả':
        a = a[a['nhom_nguoi_dung'] == academy_group]
    if academy_query.strip():
        a = a[a.pattern.map(lambda x: tim_mau_hinh(ten_mau(x) + ' ' + str(x), academy_query))]

    active_symbol = st.session_state.active_symbol_d5

    a1, a2, a3, a4 = st.columns(4)

    symbol_options = ["Tất cả"] + symbols
    default_index = (
        symbol_options.index(active_symbol)
        if active_symbol in symbols else 0
    )

    sym = a1.selectbox(
        "Mã cổ phiếu",
        symbol_options,
        index=default_index,
        key="academy_symbol_d5"
    )

    pattern = a2.selectbox(
        "Mẫu hình",
        ["Tất cả"] + sorted(a.pattern.unique()),
        format_func=lambda x: (
            "Tất cả" if x == "Tất cả" else ten_mau(x)
        )
    )

    period = a3.selectbox(
        "Thời hạn",
        ["Tất cả"] + list(DURATION.keys()),
        format_func=lambda x: DURATION.get(x, x)
    )

    state = a4.selectbox(
        "Trạng thái",
        ["Tất cả"] + sorted(a.latest_status.dropna().unique()),
        format_func=lambda x: (
            "Tất cả" if x == "Tất cả" else ten_trang_thai(x)
        )
    )

    a5, a6 = st.columns(2)

    outcome = a5.selectbox(
        "Kết quả lịch sử",
        list(KET_QUA_NHOM),
        help=("Thành công: đạt tiêu chí D4; Thất bại: chạm điều kiện thất bại D4; "
              "Chưa có kết luận: đang chờ, chưa đủ dữ liệu, không rõ hướng hoặc "
              "mất hiệu lực trước khi đủ điều kiện đánh giá. "
              "Không đồng nhất thất bại của mẫu hình với lỗ giao dịch."),
        key="academy_outcome_group_d5"
    )

    only_examples = a6.checkbox(
        "Chỉ xem ví dụ đại diện",
        value=True
    )

    if sym != "Tất cả":
        a = a[a.symbol == sym]

    if pattern != "Tất cả":
        a = a[a.pattern == pattern]

    if period != "Tất cả":
        a = a[a.duration_group == period]

    if state != "Tất cả":
        a = a[a.latest_status == state]

    if outcome != "Tất cả":
        a = a[a.outcome_group_vn == outcome]

    if only_examples:
        a = a[a.academy_example == 1]

    # Ưu tiên chọn các ví dụ có bằng chứng D3 đủ rõ để minh họa.
    event_info = {str(r['event_id']): r for r in events.to_dict('records')}
    a['uu_tien_xem_lai'] = a['event_id'].map(
        lambda eid: muc_uu_tien_lich_su(event_info.get(str(eid), {}))[0])
    academy_sort = st.selectbox('Sắp xếp ví dụ',
        ['Mới nhất', 'Ưu tiên kiểm chứng', 'Cũ nhất'],
        key='academy_history_sort')
    if academy_sort == 'Ưu tiên kiểm chứng':
        a = a.sort_values(['uu_tien_xem_lai','available_date'], ascending=[False,False])
    else:
        a = a.sort_values(['available_date','symbol'],
                          ascending=[academy_sort == 'Cũ nhất',True])
    a = a.reset_index(drop=True)

    st.caption("Kết quả được gom thành 3 nhóm cho dễ tra cứu; khi chọn mẫu hình, "
               "phần chi tiết vẫn hiển thị nguyên nhân đánh giá gốc.")
    st.write(f"**Có {len(a):,} mẫu hình lịch sử phù hợp.**")

    if a.empty:
        st.info("Không có ví dụ. Hãy thay đổi bộ lọc.")
        st.stop()

    table = a[[
        "symbol", "name_vn", "duration_sessions",
        "duration_group", "available_date",
        "status_vn", "outcome_group_vn",
        "return_5d_pct", "return_10d_pct",
        "return_20d_pct"
    ]].copy()

    table.insert(2, 'Ưu tiên kiểm chứng', a['uu_tien_xem_lai'].map(
        lambda x: 'Cao' if x >= 65 else ('Trung bình' if x >= 35 else 'Thấp')))
    table["duration_group"] = table.duration_group.map(
        lambda x: DURATION.get(x, x)
    )

    table.columns = [
        "Mã", "Mẫu hình", "Ưu tiên kiểm chứng", "Số phiên",
        "Thời hạn", "Ngày nhận diện",
        "Trạng thái", "Kết quả",
        "Lợi suất 5p (%)",
        "Lợi suất 10p (%)",
        "Lợi suất 20p (%)"
    ]

    st.dataframe(
        table,
        hide_index=True,
        width="stretch"
    )

    active_id = (st.session_state.active_event_d5 or {}).get('event_id')
    selected_default = 0
    if active_id in set(a.event_id):
        selected_default = a.index[a.event_id == active_id][0]
    selected_index = st.selectbox(
        "Chọn một mẫu hình để xem biểu đồ",
        list(range(len(a))),
        index=int(selected_default),
        format_func=lambda i: (
            f"{a.at[i, 'symbol']} · "
            f"{a.at[i, 'name_vn']} · "
            f"{a.at[i, 'available_date']} · "
            f"{a.at[i, 'outcome_group_vn']}"
        )
    )

    selected = a.iloc[selected_index].to_dict()

    matched = events[
        events.event_id == selected["event_id"]
    ]

    if not matched.empty:
        chart_event = matched.iloc[0].to_dict()
    else:
        chart_event = selected

    st.subheader(
        f"{selected['symbol']} – {ten_mau(selected['pattern'])}"
    )

    st.subheader("Giải thích và kết quả")

    b1, b2, b3, b4 = st.columns(4)

    b1.metric(
        "Thời gian hình thành",
        f"{int(selected['duration_sessions'])} phiên"
    )
    b2.metric(
        "Trạng thái",
        ten_trang_thai(selected["latest_status"])
    )
    b3.metric(
        "Kết quả",
        ten_ket_qua(selected["outcome_20"])
    )

    r20 = selected.get("return_20d_pct")
    b4.metric(
        "Lợi suất theo hướng sau 20 phiên",
        f"{r20:.2f}%" if pd.notna(r20) else "Chưa có"
    )

    st.caption(f"Chi tiết kết quả gốc: {ten_ket_qua(selected['outcome_20'])}. "
               "Kết quả lịch sử không phải khuyến nghị giao dịch.")
    st.write(
        f"**Ngày có thể nhận diện:** {selected['available_date']}"
    )
    st.write(
        f"**Ngày trạng thái:** {selected['status_date']}"
    )

    if (
        "note" in chart_event and
        pd.notna(chart_event["note"]) and
        str(chart_event["note"]).strip()
    ):
        st.info(str(chart_event["note"]))

    st.caption(
        "Kết quả được đánh giá từ dữ liệu lịch sử sau "
        "thời điểm tín hiệu có thể biết. "
        "Thành công/thất bại theo ngưỡng nghiên cứu ±3%, "
        "không phải cam kết sinh lời. "
        "Giá chưa xác minh điều chỉnh cổ tức, chia tách; "
        "lợi suất chưa tính phí và trượt giá."
    )

    st.markdown('<div class="ss-section">Biểu đồ kiểm chứng lịch sử</div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.caption('Biểu đồ mặc định tập trung vào giai đoạn hình thành mẫu hình. Nét/điểm cấu trúc chỉ lấy từ sự kiện D3.')
        academy_wide = st.toggle('Xem bối cảnh rộng hơn', key='academy_chart_wide')
        ve_bieu_do(
            selected["symbol"],
            event=chart_event,
            history_mode=True,
            history_wide=academy_wide
        )

    st.button(
        "Quay lại Smart Radar",
        on_click=chuyen_trang,
        args=("Smart Radar",)
    )


# =========================
# 7. TRADE LAB - DAY 7
# =========================

elif page == "Trade Lab":
    st.subheader("Kiểm tra chiến lược trên dữ liệu quá khứ")
    st.markdown("""**Trang này giúp m trả lời:** Nếu chỉ chọn những trường hợp có nhiều yếu tố ủng hộ thay vì làm theo từng cây nến, kết quả trong quá khứ thay đổi như thế nào? Chọn một cách lọc bên dưới rồi xem thống kê; chưa cần biết D6 là gì.""")
    st.caption("Mô phỏng theo từng sự kiện lịch sử: xác nhận tại đóng cửa phiên t, vào lệnh tại mở cửa phiên t+1. Không phải hệ thống đặt lệnh thực tế.")
    @st.cache_data(show_spinner=False)
    def tai_trade_lab_d7(mtime):
        with sqlite3.connect(f"file:{DB.resolve().as_posix()}?mode=ro", uri=True) as con:
            exists = con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='trade_lab_day7'").fetchone()
            return pd.read_sql_query("SELECT * FROM trade_lab_day7", con) if exists else pd.DataFrame()
    try:
        trades_d7 = tai_trade_lab_d7(DB.stat().st_mtime_ns)
    except Exception as exc:
        st.error(f"Lỗi đọc dữ liệu Trade Lab: {exc}")
        st.stop()
    if trades_d7.empty:
        st.info("Chưa có kết quả D7. Chạy: python -m scripts.trade_lab_day7 rồi python -m scripts.audit_day7")
        st.stop()
    if trades_d7['exit_date'].max() > latest:
        st.error("Phát hiện ngày thoát lệnh sau ngày dữ liệu cuối. Kiểm tra lại D7.")
        st.stop()
    st.warning("Dữ liệu nguồn chưa xác minh điều chỉnh giá. Kết quả là backtest thử nghiệm, chưa phản ánh thực thi giao dịch, trượt giá, thuế và ràng buộc vốn. Lệnh BÁN giả lập vị thế short, không mặc nhiên khả thi trên thị trường cổ phiếu cơ sở Việt Nam.")

    st.markdown("### Chọn mức độ lọc tín hiệu")
    options_trade = [
        "1 · Chỉ cần mẫu hình được xác nhận",
        "2 · Mẫu hình + nhiều chỉ báo đồng hướng",
        "3 · Lọc chặt hơn: mẫu hình giá + nhiều chỉ báo",
    ]
    mode = st.radio(
        "Chọn cách đánh giá", options_trade, index=1, horizontal=True,
        help="1: Tất cả mẫu hình được xác nhận. 2: Chỉ giữ sự kiện đã vượt quy tắc điểm kỹ thuật lịch sử. 3: Như 2 nhưng bỏ mẫu hình nến đơn lẻ, chỉ chọn mẫu hình giá.",
    )
    if mode == options_trade[0]:
        st.info("**Cách 1 — Đối chứng:** Chỉ cần mô hình được xác nhận, không có bước lọc chỉ báo bổ sung. Bao gồm cả nến Nhật đơn lẻ.")
    elif mode == options_trade[1]:
        st.info("**Cách 2 — Nhiều yếu tố:** Chỉ giữ sự kiện có điểm kỹ thuật lịch sử đạt ngưỡng theo hướng mẫu hình. Đây là bộ lọc có sẵn của SmartSignal (tên kỹ thuật: D6), không phải xác suất thắng.")
    else:
        st.info("**Cách 3 — Chặt hơn:** Phải là **mẫu hình giá nhiều phiên** (ví dụ Hai đáy, Tam giác) và vượt bộ lọc kỹ thuật lịch sử. Nến đơn lẻ không đủ điều kiện. Chưa yêu cầu hai mẫu hình độc lập cùng xuất hiện, vì dữ liệu lịch sử chưa kiểm chứng được điều đó.")
    c2,c3,c4 = st.columns(3)
    symbol_d7 = c2.selectbox("Cổ phiếu", ["Tất cả"]+sorted(trades_d7.symbol.unique()), key="d7_symbol")
    direction_d7 = c3.selectbox("Hướng giả lập", ["Tất cả", "UP", "DOWN"], format_func=lambda v: {"UP":"Kịch bản tăng", "DOWN":"Kịch bản giảm (giả lập bán khống)", "Tất cả":"Tất cả"}[v])
    pattern_d7 = c4.selectbox("Loại mẫu hình", ["Tất cả"]+sorted(trades_d7.pattern.unique()), format_func=lambda v: ten_mau(v) if v!="Tất cả" else v)
    d7 = trades_d7.copy()
    if mode in options_trade[1:]:
        d7 = d7[((d7.direction=="UP")&(d7.historical_d6_decision=="MUA")) | ((d7.direction=="DOWN")&(d7.historical_d6_decision=="BAN"))]
    if mode == options_trade[2]:
        d7 = d7[~d7.pattern.astype(str).isin(CANDLE_CODES)]
    if symbol_d7 != "Tất cả": d7 = d7[d7.symbol==symbol_d7]
    if direction_d7 != "Tất cả": d7 = d7[d7.direction==direction_d7]
    if pattern_d7 != "Tất cả": d7 = d7[d7.pattern==pattern_d7]
    if d7.empty:
        st.info("Không có giao dịch đủ điều kiện với lựa chọn này. Hãy thử mức lọc khác hoặc chọn Tất cả cổ phiếu.")
        st.stop()

    st.caption(f"**Số giao dịch qua lọc:** {len(d7):,} / {len(trades_d7):,} giao dịch lịch sử có kết quả. Mức lọc chặt hơn thường làm giảm số giao dịch; không đồng nghĩa tỷ suất cao hơn.")
    wins = int((d7.net_return_pct>0).sum())
    positives = d7.loc[d7.net_return_pct>0,'net_return_pct'].sum()
    negatives = -d7.loc[d7.net_return_pct<0,'net_return_pct'].sum()
    profit_factor = (positives/negatives) if negatives>0 else None
    z1,z2,z3,z4,z5 = st.columns(5)
    z1.metric("Số giao dịch", len(d7))
    z2.metric("Tỷ lệ thắng (sau phí)", f"{100*wins/len(d7):.1f}%")
    z3.metric("Lợi suất TB/giao dịch", f"{d7.net_return_pct.mean():.2f}%")
    z4.metric("Lãi/lỗ theo mức rủi ro (R)", f"{d7.r_multiple.mean():.2f}R", help="R đo kết quả theo số tiền rủi ro dự kiến trước giao dịch; ở đây là thống kê trước phí.")
    z5.metric("Lãi gộp / lỗ gộp", f"{profit_factor:.2f}" if profit_factor is not None else "N/A", help="Còn gọi Profit Factor. Trên 1 nghĩa là tổng lãi của lệnh thắng lớn hơn tổng lỗ của lệnh thua trong mẫu.")
    st.caption("Thống kê theo giao dịch độc lập; các tín hiệu có thể chồng lấn, chưa mô phỏng danh mục, vốn ban đầu hay sức mua. Không cộng dồn lợi nhuận như một chiến lược danh mục.")
    with st.expander('📊 Phân tích kết quả theo mẫu hình và giai đoạn', expanded=False):
        breakdown=d7.copy()
        breakdown['Nhóm mẫu hình']=breakdown['pattern'].map(ten_mau)
        grouped=breakdown.groupby('Nhóm mẫu hình',dropna=False).agg(
            Giao_dịch=('net_return_pct','size'),Lợi_suất_TB=('net_return_pct','mean'),
            Tỷ_lệ_thắng=('net_return_pct',lambda x:round(100*(x>0).mean(),1)))
        grouped=grouped.rename(columns={'Giao_dịch':'Số giao dịch','Lợi_suất_TB':'Lợi suất TB (%)','Tỷ_lệ_thắng':'Thắng (%)'})
        st.dataframe(grouped.sort_values('Số giao dịch',ascending=False).round(2),use_container_width=True)
        st.caption('Không so sánh kết quả ít giao dịch như bằng chứng tốt hơn; các tín hiệu có thể lặp hoặc chồng lấn.')
        breakdown['Năm']=breakdown['entry_date'].astype(str).str[:4]
        years=breakdown.groupby('Năm').agg(**{'Số giao dịch':('net_return_pct','size'), 'Lợi suất TB (%)':('net_return_pct','mean')})
        st.dataframe(years.round(2),use_container_width=True)
        st.caption('Phân nhóm theo ngày vào lệnh; đây là thống kê mô tả, chưa phải kiểm thử ngoài mẫu hoặc vốn danh mục.')

    st.warning("**Không chọn quy tắc chỉ vì backtest có lãi cao nhất.** Cần kiểm tra đầu vào lịch sử không dùng dữ liệu tương lai, tách giai đoạn kiểm thử ngoài mẫu, ảnh hưởng của cổ tức/chia tách, phí và trượt giá. Cách 3 hiện là lọc thêm trên các giao dịch mô phỏng đã lưu, chưa phải chiến lược mới được tái kiểm định toàn bộ.")
    view = d7.sort_values(['confirmed_date','symbol'], ascending=[False,True]).copy()
    view['Mẫu hình'] = view.pattern.map(ten_mau)
    view['Loại'] = view.direction.map({'UP':'MUA giả lập','DOWN':'BÁN giả lập'})
    view['Kết quả'] = view.exit_reason.map({'TARGET':'Chạm Target','TARGET_GAP':'Gap qua Target','STOP':'Chạm Stop','STOP_GAP':'Gap qua Stop','STOP_FIRST':'Cùng nến: ưu tiên Stop','TIME_EXIT':'Thoát hết thời hạn'})
    st.dataframe(view[['symbol','Mẫu hình','Loại','confirmed_date','entry_date','exit_date','entry_price','stop_price','target_price','exit_price','Kết quả','net_return_pct','r_multiple','historical_d6_decision']].rename(columns={'symbol':'Mã','confirmed_date':'Xác nhận','entry_date':'Vào lệnh','exit_date':'Thoát lệnh','entry_price':'Entry','stop_price':'Stop','target_price':'Target','exit_price':'Exit','net_return_pct':'Lợi suất ròng (%)','r_multiple':'R','historical_d6_decision':'Đánh giá kỹ thuật lúc đó'}), hide_index=True, width='stretch')
    with st.expander("Giải nghĩa các thuật ngữ", expanded=False):
        st.markdown("**Mẫu hình xác nhận:** đã đáp ứng điều kiện nhận diện, không chắc giá đi đúng hướng. **Điểm kỹ thuật (D6):** điểm tổng hợp EMA, RSI, MACD, mẫu hình, khối lượng và các yếu tố liên quan. **Backtest:** mô phỏng quá khứ. **Thắng:** lợi suất giao dịch sau chi phí mô hình lớn hơn 0. **Profit Factor:** tổng lợi nhuận từ các lệnh thắng chia cho trị tuyệt đối tổng thua lỗ.")
    st.download_button("Xuất CSV giao dịch đang lọc", d7.to_csv(index=False).encode('utf-8-sig'), file_name='smartsignal_day7_filtered.csv', mime='text/csv')

    st.subheader("Xem lại một giao dịch trên biểu đồ")
    options = view.to_dict('records')
    idx = st.selectbox("Chọn giao dịch", list(range(len(options))), format_func=lambda i: f"{options[i]['symbol']} · {ten_mau(options[i]['pattern'])} · {options[i]['confirmed_date']} · {options[i]['exit_reason']}")
    selected_d7 = options[idx]
    eventmatch = events[events.event_id == selected_d7['event_id']]
    if not eventmatch.empty:
        e7 = eventmatch.iloc[0].to_dict()
        e7['available_date'] = selected_d7['confirmed_date']
        e7['status_date'] = selected_d7['confirmed_date']
        ve_bieu_do(selected_d7['symbol'], event=e7, history_mode=True)
    else:
        st.warning('Không tìm được sự kiện mẫu hình gốc để vẽ.')
    fig7 = go.Figure()
    fig7.add_trace(go.Scatter(x=[selected_d7['entry_date'],selected_d7['exit_date']], y=[selected_d7['entry_price'],selected_d7['exit_price']], mode='markers+lines', name='Entry → Exit'))
    fig7.add_hline(y=selected_d7['stop_price'], line_dash='dash', annotation_text='Stop')
    fig7.add_hline(y=selected_d7['target_price'], line_dash='dash', annotation_text='Target')
    fig7.update_layout(height=270, title='Mức giá mô phỏng Entry / Stop / Target / Exit', xaxis_title='Ngày', yaxis_title='Giá (đơn vị nguồn)')
    st.plotly_chart(fig7, width='stretch')
    st.caption(f"Xác nhận: {selected_d7['confirmed_date']} · Mở lệnh: {selected_d7['entry_date']} · Thoát lệnh: {selected_d7['exit_date']} · Số phiên giữ: {selected_d7['holding_sessions']}. Nếu Stop và Target cùng chạm trong một nến, ưu tiên Stop (giả định thận trọng).")

    st.subheader("Trade Planner – Ước tính R/R thủ công")
    st.caption("Công cụ tính độc lập, không phát sinh lệnh hoặc thay đổi database.")
    p1,p2,p3,p4 = st.columns(4)
    plan_side = p1.selectbox('Hướng giao dịch', ['MUA','BÁN giả lập'])
    plan_entry = p2.number_input('Entry', min_value=0.01, value=float(selected_d7['entry_price']), step=0.1, format='%.3f')
    plan_stop = p3.number_input('Stop-loss', min_value=0.01, value=float(selected_d7['stop_price']), step=0.1, format='%.3f')
    plan_target = p4.number_input('Take-profit', min_value=0.01, value=float(selected_d7['target_price']), step=0.1, format='%.3f')
    risk = (plan_entry-plan_stop) if plan_side=='MUA' else (plan_stop-plan_entry)
    reward = (plan_target-plan_entry) if plan_side=='MUA' else (plan_entry-plan_target)
    if risk <= 0 or reward <= 0:
        st.warning('Vị trí Stop/Target chưa hợp lệ với hướng giao dịch đã chọn.')
    else:
        st.metric('Risk/Reward kế hoạch', f'1 : {reward/risk:.2f}')
        st.write(f'Rủi ro mỗi đơn vị: **{risk:.3f}** · Kỳ vọng lợi nhuận mục tiêu mỗi đơn vị: **{reward:.3f}**')


elif page == 'Kịch bản giá':
    render_scenarios(DB, events=events)

elif page == 'Giao dịch ảo':
    render_paper(DB)

elif page == 'Học từ đầu':
    render_lessons()

elif page == 'Giải thích thị trường':
    render_explainer(DB, events=events)

elif page == 'Hướng dẫn':
    st.markdown('<div class="ss-guide-head"><h2>SmartSignal giúp bạn làm gì?</h2><p>Một công cụ giúp người mới quan sát cổ phiếu qua biểu đồ, nhận diện mẫu hình, hiểu các dấu hiệu kỹ thuật và xem lại hiệu quả mô phỏng trong quá khứ. Bạn không cần biết D1–D8 để sử dụng.</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="ss-section">Bắt đầu trong 3 bước</div>', unsafe_allow_html=True)
    h1, h2, h3 = st.columns(3)
    for col, n, title, body in [
        (h1, '01', 'Tìm dấu hiệu đáng chú ý', 'Vào Smart Radar. Chọn một mã cổ phiếu hoặc lọc các dấu hiệu đang hình thành, chờ xác nhận và vừa xác nhận.'),
        (h2, '02', 'Xem bằng mắt trên biểu đồ', 'Vào Chart Analyzer. Chọn Tín hiệu hiện tại để kiểm tra các nến, xu hướng và những mẫu hình hỗ trợ nhau.'),
        (h3, '03', 'Hiểu ý nghĩa, rồi tự đánh giá', 'Đọc giải thích mẫu hình và lý do hệ thống chấm điểm. Nếu cần, xem lại các ví dụ và kết quả mô phỏng lịch sử.')
    ]:
        with col:
            with st.container(border=True):
                st.markdown(f'<div class="ss-step">BƯỚC {n}</div><div class="ss-guide-card-title">{title}</div><div class="ss-guide-card-body">{body}</div>', unsafe_allow_html=True)
    st.button('Mở thư viện kiến thức 32 mẫu hình →', key='help_to_library', on_click=chuyen_trang, args=('Thư viện kiến thức',))
    st.markdown('<div class="ss-section">Bốn chức năng — mỗi chức năng trả lời một câu hỏi</div>', unsafe_allow_html=True)
    for n, name, question, detail in [
        ('1', 'Smart Radar', '“Hôm nay có dấu hiệu nào đáng xem?”', 'Bộ lọc các sự kiện mẫu hình của các cổ phiếu đang theo dõi. Một cổ phiếu có thể có nhiều dòng vì xuất hiện nhiều mẫu hình. Chỉ là danh sách theo dõi, không phải danh sách cổ phiếu nên mua.'),
        ('2', 'Chart Analyzer', '“Dấu hiệu đó có thực sự hiện trên biểu đồ không?”', 'Có hai chế độ: **Tín hiệu hiện tại** để kiểm tra những mẫu hình gần đây; **Lịch sử mẫu hình** để chọn lại một ngày trong quá khứ và hiểu đặc điểm của mẫu hình tại thời điểm đó. Mẫu hình hỗ trợ nhau được thể hiện trong phần giải thích đồng thuận.'),
        ('3', 'Pattern Academy', '“Doji, Sao Mai, Hai đáy nghĩa là gì?”', 'Thư viện giải thích cách hình thành, tâm lý mua/bán, điều kiện xác nhận và ví dụ đã từng xảy ra. Dành cho người mới học phân tích kỹ thuật.'),
        ('4', 'Trade Lab', '“Lọc thêm chỉ báo thay vì giao dịch từng cây nến có khác gì?”', 'So sánh ba mức: chỉ xác nhận mẫu hình, lọc thêm nhiều yếu tố kỹ thuật, và chỉ giữ mẫu hình giá nhiều phiên cùng bộ lọc kỹ thuật. Đây là mô phỏng lịch sử, không đặt lệnh thật.'),
    ]:
        with st.expander(f'{n}. {name} — {question}', expanded=(n == '1')):
            st.write(detail)
            st.button(f'Mở {name} →', key=f'customer_help_{n}', on_click=chuyen_trang, args=(name,))
    st.markdown('<div class="ss-section">Ví dụ dễ hiểu: nếu thấy nến Doji và mẫu hình Hai đáy?</div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('**Doji** là nến có giá mở cửa và đóng cửa gần bằng nhau. Nó thường thể hiện sự **lưỡng lự giữa bên mua và bên bán**, chứ bản thân không nói chắc giá sẽ tăng hay giảm.')
        st.markdown('**Hai đáy** là cấu trúc giá tạo hai vùng đáy gần nhau. Nó có thể gợi ý sức bán đang yếu đi, nhưng thường cần giá vượt đường **neckline** và các điều kiện xác nhận khác trước khi gọi là mẫu hình đã xác nhận.')
        st.markdown('**Khi cả hai cùng xuất hiện:** xem chúng có thực sự hỗ trợ cùng một kịch bản không, có trùng lặp bằng chứng không, và mẫu hình nào còn cần xác nhận. SmartSignal có phần đánh giá **đồng thuận mẫu hình**, nhưng không cộng điểm vô điều kiện hay tự biến thành lệnh MUA.')
        st.button('Mở biểu đồ để xem cách đọc →', key='help_example_chart', on_click=chuyen_trang, args=('Chart Analyzer',))
    st.markdown('<div class="ss-section">Hiểu kết quả trong 1 phút</div>', unsafe_allow_html=True)
    with st.container(border=True):
        l, r = st.columns(2)
        with l:
            st.markdown('**Đang hình thành:** mẫu hình còn đang xuất hiện, chưa hoàn tất.')
            st.markdown('**Chờ xác nhận:** hình dạng bước đầu đã có, còn thiếu điều kiện xác nhận.')
            st.markdown('**Đã xác nhận:** thỏa điều kiện nhận diện của thuật toán, không bảo đảm giá đi đúng kỳ vọng.')
            st.markdown('**Mất hiệu lực:** giá hoặc cấu trúc đã vi phạm điều kiện mẫu hình.')
        with r:
            st.markdown('**Điểm tăng / giảm:** điểm quy tắc tổng hợp các yếu tố kỹ thuật, **không phải % xác suất thắng**.')
            st.markdown('**MUA / BÁN / CHỜ:** kết quả phân loại của mô hình, **không phải khuyến nghị đặt lệnh**.')
            st.markdown('**Đồng thuận:** nhiều mẫu hình gần nhau hỗ trợ cùng hướng, có kiểm soát bằng chứng trùng lặp.')
            st.markdown('**Mâu thuẫn:** các mẫu hình phát tín hiệu ngược hướng; cần cẩn trọng khi diễn giải.')
    st.markdown('<div class="ss-section">Câu hỏi thường gặp</div>', unsafe_allow_html=True)
    with st.expander('Tôi chưa biết gì về cổ phiếu, nên bắt đầu ở đâu?'):
        st.write('Vào **Pattern Academy** học Doji và các mẫu hình cơ bản; sau đó mở **Smart Radar** tìm một mã, chuyển sang **Chart Analyzer** để xem nến thực tế. Đừng bắt đầu bằng cách xem điểm MUA/BÁN rồi quyết định giao dịch.')
    with st.expander('Một mã có nhiều mẫu hình cùng lúc thì chọn cái nào?'):
        st.write('Không nhất thiết phải chọn một. Mở **Chart Analyzer → Tín hiệu hiện tại**, chọn mã và sự kiện chính. Hệ thống hiển thị các mẫu hình hỗ trợ hoặc mâu thuẫn trong phần đồng thuận, đồng thời vẫn giữ tình trạng xác nhận riêng của từng mẫu hình.')
    with st.expander('Tín hiệu hiện tại có phải dữ liệu thời gian thực không?'):
        st.write('Không. Hệ thống hiện phân tích **nến ngày sau khi kết thúc phiên**, và chỉ cập nhật khi dữ liệu SSI được đồng bộ thành công. Ngày dữ liệu mới nhất được hiển thị ở đầu trang.')
    with st.expander('Vì sao mẫu hình đã xác nhận mà kết luận vẫn CHỜ?'):
        st.write('Vì đánh giá còn xem xu hướng EMA, RSI, MACD, khối lượng, phân kỳ và mức độ đồng thuận; mẫu hình đã xác nhận không đồng nghĩa các tiêu chí khác cũng đạt.')
    with st.expander('SmartSignal có giao dịch thay tôi hay đảm bảo lợi nhuận không?'):
        st.write('Không. SmartSignal chỉ hỗ trợ nghiên cứu và mô phỏng. Việc xác nhận một mẫu hình hay lợi suất backtest không bảo đảm kết quả đầu tư thực tế.')
    with st.expander('Thiết lập kỹ thuật / Đồng bộ dữ liệu (dành cho người vận hành)', expanded=False):
        st.markdown('**Hệ thống hoạt động thế nào?** Kết nối SSI tải dữ liệu nến ngày → tính chỉ báo → nhận diện mẫu hình → đánh giá ví dụ lịch sử → lọc các tín hiệu đang quan sát → chấm điểm → mô phỏng → kiểm toán. Các bước này được gọi nội bộ là D1–D8, khách hàng không cần thao tác từng bước.')
        st.markdown('**Tự động cập nhật:** Windows Task Scheduler đã được cấu hình chạy vào **18:00, thứ Hai–thứ Sáu**, khi máy bật và user Windows đăng nhập. Đây là lịch trên máy, không bảo đảm dữ liệu SSI đã xuất bản đúng thời điểm.')
        st.markdown('**Đồng bộ thủ công:** chỉ thêm nến giá, không tự tính lại toàn bộ phân tích. Nếu có nến mới phải chạy bộ điều phối. Không chạy cùng lúc với Task Scheduler hoặc khi đang có tiến trình ghi SQLite.')
        with st.container(border=True):
            st.markdown('**Tùy chọn SSI nâng cao — chỉ dành cho người vận hành**')
            st.caption('Không cần API Key để chỉ xem các kết quả đã có trên dashboard. Không dán hoặc chia sẻ API Key/Secret trong ảnh, log hay chat.')
            x, y = st.columns(2)
            if x.button('Kiểm tra nến mới (không ghi)', key='customer_preview_ssi', use_container_width=True):
                run_sync(False)
            if y.button('Đồng bộ giá thủ công (cần tính lại phân tích)', key='customer_apply_ssi', use_container_width=True):
                run_sync(True)
        st.code('python -m scripts.daily_pipeline --status\npython -m scripts.daily_pipeline --rebuild', language='powershell')
    st.markdown('<div class="ss-guide-note">Ghi nhớ: SmartSignal giúp giải thích dấu hiệu thị trường chứ không dự báo chắc chắn. Khi chưa rõ vì sao có tín hiệu, hãy xem biểu đồ và điều kiện xác nhận trước.</div>', unsafe_allow_html=True)
