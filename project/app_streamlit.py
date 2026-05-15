import time
import streamlit as st
from datetime import date   
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

API = "http://127.0.0.1:5002"
BASE_URL = API

def safe(res):
    try:
        return res.json().get("data", [])
    except:
        return []

st.set_page_config(
    page_title="EMS — Enterprise Management",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">

<style>
    /* ── ROOT VARIABLES ─────────────────────────────── */
    :root {
        --bg:        #06080f;
        --surface:   #0d1117;
        --card:      #111827;
        --border:    rgba(255,255,255,0.07);
        --border-hi: rgba(99,179,237,0.35);
        --accent1:   #3b82f6;
        --accent2:   #8b5cf6;
        --accent3:   #06b6d4;
        --green:     #10b981;
        --red:       #ef4444;
        --amber:     #f59e0b;
        --text:      #f1f5f9;
        --muted:     #64748b;
        --font-head: 'Cormorant Garamond', Georgia, serif;
        --font-body: 'Plus Jakarta Sans', sans-serif;
    }

    /* ── GLOBAL ─────────────────────────────────────── */
    html, body, .stApp {
        background: var(--bg);
        font-family: var(--font-body);
        color: var(--text);
    }

    /* noise texture overlay */
    .stApp::before {
        content: '';
        position: fixed;
        inset: 0;
        background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.025'/%3E%3C/svg%3E");
        pointer-events: none;
        z-index: 0;
        opacity: 0.4;
    }

    /* ── SIDEBAR ────────────────────────────────────── */
    [data-testid="stSidebar"] {
        background: var(--surface) !important;
        border-right: 1px solid var(--border);
    }
    [data-testid="stSidebar"] * { color: var(--text) !important; }
    [data-testid="stSidebar"] .stRadio label {
        font-family: var(--font-body) !important;
        font-size: 14px !important;
        font-weight: 500 !important;
    }

    /* ── SIDEBAR PROFILE CARD ───────────────────────── */
    .profile-card {
        background: linear-gradient(135deg, #0f172a, #1e293b);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 24px 20px;
        text-align: center;
        margin-bottom: 28px;
        position: relative;
        overflow: hidden;
    }
    .profile-card::before {
        content: '';
        position: absolute;
        top: -40px; right: -40px;
        width: 120px; height: 120px;
        background: radial-gradient(circle, rgba(59,130,246,0.15), transparent 70%);
        border-radius: 50%;
    }
    .avatar {
        width: 60px; height: 60px;
        background: linear-gradient(135deg, var(--accent1), var(--accent2));
        border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-family: var(--font-body);
        font-size: 20px; font-weight: 700;
        color: #fff;
        margin: 0 auto 14px;
        box-shadow: 0 0 0 4px rgba(59,130,246,0.2);
    }
    .profile-name {
        font-family: var(--font-head);
        font-size: 20px; font-weight: 700;
        color: #fff;
        letter-spacing: 0.5px;
    }
    .role-badge {
        display: inline-block;
        background: linear-gradient(135deg, var(--accent1), var(--accent2));
        color: #fff;
        font-size: 10px; font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        padding: 4px 12px;
        border-radius: 20px;
        margin-top: 8px;
        font-family: var(--font-body);
    }
    .emp-id {
        font-size: 11px;
        color: var(--muted);
        margin-top: 8px;
        font-family: var(--font-body);
    }

    /* ── PAGE HEADER ────────────────────────────────── */
    .page-header {
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        margin-bottom: 32px;
        padding-bottom: 24px;
        border-bottom: 1px solid var(--border);
    }
    .page-title {
        font-family: var(--font-head);
        font-size: 38px; font-weight: 700;
        color: var(--text);
        line-height: 1;
        margin: 0;
        letter-spacing: 0.5px;
    }
    .page-subtitle {
        font-size: 13px;
        color: var(--muted);
        margin-top: 6px;
        font-weight: 400;
        font-family: var(--font-body);
    }
    .page-date {
        font-size: 12px;
        color: var(--muted);
        background: var(--card);
        border: 1px solid var(--border);
        padding: 6px 14px;
        border-radius: 8px;
        font-weight: 500;
        font-family: var(--font-body);
    }

    /* ── METRIC CARDS ───────────────────────────────── */
    .kpi-card {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 24px;
        position: relative;
        overflow: hidden;
        transition: border-color 0.2s, transform 0.2s;
    }
    .kpi-card:hover {
        border-color: var(--border-hi);
        transform: translateY(-3px);
    }
    .kpi-card::after {
        content: '';
        position: absolute;
        bottom: 0; left: 0; right: 0;
        height: 2px;
        background: var(--accent-color, var(--accent1));
        border-radius: 0 0 16px 16px;
    }
    .kpi-icon {
        font-size: 26px; margin-bottom: 14px;
    }
    .kpi-label {
        font-size: 11px; font-weight: 700;
        letter-spacing: 1.2px;
        text-transform: uppercase;
        color: var(--muted);
        margin-bottom: 8px;
        font-family: var(--font-body);
    }
    .kpi-value {
        font-family: var(--font-head);
        font-size: 40px; font-weight: 700;
        color: var(--text);
        line-height: 1;
    }
    .kpi-sub {
        font-size: 12px; color: var(--muted);
        margin-top: 6px;
        font-family: var(--font-body);
    }

    /* ── SECTION TITLE ──────────────────────────────── */
    .section-title {
        font-family: var(--font-head);
        font-size: 22px; font-weight: 600;
        color: var(--text);
        margin: 32px 0 16px;
        display: flex; align-items: center; gap: 10px;
        letter-spacing: 0.3px;
    }
    .section-title::after {
        content: '';
        flex: 1;
        height: 1px;
        background: var(--border);
    }

    /* ── DEPT CARDS ─────────────────────────────────── */
    .dept-card {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 20px;
        transition: border-color 0.2s, transform 0.2s;
    }
    .dept-card:hover {
        border-color: var(--border-hi);
        transform: translateY(-2px);
    }
    .dept-name {
        font-family: var(--font-head);
        font-size: 18px; font-weight: 700;
        color: var(--text);
        margin-bottom: 16px;
        padding-bottom: 10px;
        border-bottom: 2px solid var(--accent1);
        display: inline-block;
        letter-spacing: 0.3px;
    }
    .progress-bar {
        background: rgba(255,255,255,0.07);
        border-radius: 6px;
        overflow: hidden;
        height: 6px;
        margin: 8px 0 14px;
    }
    .progress-fill {
        height: 100%;
        background: linear-gradient(90deg, var(--accent1), var(--accent3));
        border-radius: 6px;
    }
    .dept-stats {
        display: flex;
        justify-content: space-between;
        font-size: 13px;
    }
    .dept-stat-label { color: var(--muted); margin-bottom: 3px; font-size: 11px; font-family: var(--font-body); }
    .dept-stat-value { color: var(--text); font-weight: 700; font-family: var(--font-body); }

    /* ── STATUS BADGES ──────────────────────────────── */
    .badge {
        display: inline-block;
        padding: 5px 12px;
        border-radius: 20px;
        font-size: 11px; font-weight: 700;
        letter-spacing: 0.5px;
        font-family: var(--font-body);
    }
    .badge-P  { background: rgba(16,185,129,0.15); color: #10b981; border: 1px solid rgba(16,185,129,0.3); }
    .badge-A  { background: rgba(239,68,68,0.15);  color: #ef4444; border: 1px solid rgba(239,68,68,0.3); }
    .badge-L  { background: rgba(245,158,11,0.15); color: #f59e0b; border: 1px solid rgba(245,158,11,0.3); }
    .badge-UL { background: rgba(168,85,247,0.15); color: #a855f7; border: 1px solid rgba(168,85,247,0.3); }
    .badge-HD { background: rgba(6,182,212,0.15);  color: #06b6d4; border: 1px solid rgba(6,182,212,0.3); }

    /* ── ATTENDANCE ROW ─────────────────────────────── */
    .att-row {
        display: flex; align-items: center;
        padding: 12px 0;
        border-bottom: 1px solid var(--border);
    }
    .att-header {
        font-size: 11px; font-weight: 700;
        letter-spacing: 1px; text-transform: uppercase;
        color: var(--muted);
        background: rgba(255,255,255,0.03);
        border-radius: 8px;
        padding: 10px 12px;
        font-family: var(--font-body);
    }

    /* ── SALARY CARD ────────────────────────────────── */
    .salary-card {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 28px;
    }
    .salary-final {
        font-family: var(--font-head);
        font-size: 52px; font-weight: 700;
        background: linear-gradient(135deg, var(--accent1), var(--accent3));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        letter-spacing: 0.5px;
    }
    .salary-row {
        display: flex; justify-content: space-between;
        align-items: center;
        padding: 10px 0;
        border-bottom: 1px solid var(--border);
        font-size: 14px;
        font-family: var(--font-body);
    }
    .salary-row:last-child { border-bottom: none; }
    .salary-row-label { color: var(--muted); }
    .salary-row-value { color: var(--text); font-weight: 600; }
    .cut { color: var(--red) !important; }

    /* ── FORM INPUTS ────────────────────────────────── */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input {
        background: var(--card) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
        color: var(--text) !important;
        font-family: var(--font-body) !important;
        padding: 10px 14px !important;
    }
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus {
        border-color: var(--accent1) !important;
        box-shadow: 0 0 0 3px rgba(59,130,246,0.12) !important;
    }
    .stSelectbox > div > div {
        background: var(--card) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
        color: var(--text) !important;
    }
    label, .stTextInput label, .stSelectbox label, .stNumberInput label {
        color: var(--muted) !important;
        font-size: 12px !important;
        font-weight: 600 !important;
        letter-spacing: 0.5px !important;
        text-transform: uppercase !important;
        font-family: var(--font-body) !important;
    }

    /* ── BUTTONS ────────────────────────────────────── */
    .stButton > button {
        background: linear-gradient(135deg, var(--accent1), var(--accent2));
        color: #fff !important;
        border: none !important;
        border-radius: 10px !important;
        font-family: var(--font-body) !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        padding: 10px 20px !important;
        transition: all 0.2s !important;
        letter-spacing: 0.3px;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 20px rgba(59,130,246,0.3) !important;
    }

    /* ── TABS ───────────────────────────────────────── */
    .stTabs [data-baseweb="tab-list"] {
        background: var(--card);
        border-radius: 12px;
        padding: 6px;
        gap: 4px;
        border: 1px solid var(--border);
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 8px;
        color: var(--muted) !important;
        font-family: var(--font-body) !important;
        font-weight: 600 !important;
        font-size: 13px !important;
        padding: 8px 18px !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, var(--accent1), var(--accent2)) !important;
        color: #fff !important;
    }

    /* ── RADIO ──────────────────────────────────────── */
    .stRadio > div {
        gap: 8px;
    }
    .stRadio > div > label {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 8px 16px;
        cursor: pointer;
        font-size: 13px !important;
        font-weight: 600 !important;
        font-family: var(--font-body) !important;
        color: var(--text) !important;
        transition: all 0.2s;
    }
    .stRadio > div > label:hover {
        border-color: var(--border-hi);
    }

    /* ── ALERTS ─────────────────────────────────────── */
    .stAlert {
        background: var(--card) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
        color: var(--text) !important;
        font-family: var(--font-body) !important;
    }

    /* ── DATAFRAME ──────────────────────────────────── */
    .stDataFrame {
        border-radius: 12px;
        border: 1px solid var(--border);
        overflow: hidden;
    }
    .dataframe th {
        background: rgba(59,130,246,0.15) !important;
        color: var(--text) !important;
        font-weight: 700 !important;
        font-family: var(--font-body) !important;
        font-size: 12px !important;
        letter-spacing: 0.5px;
        text-transform: uppercase;
    }
    .dataframe td {
        color: #cbd5e1 !important;
        font-family: var(--font-body) !important;
        font-size: 13px !important;
    }
    .dataframe tr:hover td {
        background: rgba(59,130,246,0.05) !important;
    }

    /* ── LOGIN ──────────────────────────────────────── */
    .login-card {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 20px;
        padding: 44px 40px;
        box-shadow: 0 32px 64px rgba(0,0,0,0.5);
    }
    .login-logo {
        width: 72px; height: 72px;
        background: linear-gradient(135deg, var(--accent1), var(--accent2));
        border-radius: 18px;
        display: flex; align-items: center; justify-content: center;
        font-family: var(--font-head);
        font-size: 26px; font-weight: 700;
        color: #fff;
        margin: 0 auto 22px;
        box-shadow: 0 12px 30px rgba(59,130,246,0.3);
        letter-spacing: 1px;
    }
    .login-title {
        font-family: var(--font-head);
        font-size: 32px; font-weight: 700;
        color: var(--text);
        text-align: center;
        margin-bottom: 4px;
        letter-spacing: 0.5px;
    }
    .login-sub {
        font-size: 13px; color: var(--muted);
        text-align: center; margin-bottom: 28px;
        font-family: var(--font-body);
    }

    /* ── NAV SEPARATOR ──────────────────────────────── */
    .nav-sep {
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        color: var(--muted);
        padding: 4px 0 8px;
        margin-top: 8px;
        font-family: var(--font-body);
    }

    /* ── DIVIDER ────────────────────────────────────── */
    hr {
        border: none;
        border-top: 1px solid var(--border);
        margin: 16px 0;
    }

    /* ── PAGINATION ─────────────────────────────────── */
    /* disabled pagination buttons get muted style */
    .stButton > button:disabled {
        background: var(--card) !important;
        color: var(--muted) !important;
        border: 1px solid var(--border) !important;
        box-shadow: none !important;
        transform: none !important;
        cursor: not-allowed !important;
        opacity: 0.5 !important;
    }
</style>
""", unsafe_allow_html=True)

# ─── SESSION STATE ───────────────────────────────────
if "s" not in st.session_state:
    st.session_state.s = requests.Session()
if "login" not in st.session_state:
    st.session_state.login = False
if "user" not in st.session_state:
    st.session_state.user = {}

# ─── LOGIN PAGE ───────────────────────────────────────
if not st.session_state.login:
    col1, col2, col3 = st.columns([1, 1.4, 1])

    with col2:
        st.markdown('<br><br>', unsafe_allow_html=True)
        st.markdown("""
        <div class="login-card">
            <div class="login-logo">EMS</div>
            <div class="login-title">Enterprise Management</div>
            <div class="login-sub">Secure Access Portal · v2.0</div>
        </div>
        """, unsafe_allow_html=True)

        option = st.radio("", ["Sign In", "Create Account"], horizontal=True)

        # ================= SIGN IN =================
        if option == "Sign In":
            username = st.text_input("Username", placeholder="your.username")
            password = st.text_input("Password", type="password", placeholder="••••••••")

            if st.button("Access Dashboard →", use_container_width=True):
                if username and password:
                    try:
                        response = st.session_state.s.post(
                            f"{API}/Auth/login",
                            json={"username": username, "password": password},
                            timeout=5
                        )

                        if response.status_code == 200:
                            data = response.json()
                            st.session_state.login = True
                            st.session_state.user = data.get("data", {})
                            st.success("Login successful")
                            time.sleep(0.5)
                            st.rerun()

                        elif response.status_code == 401:
                            st.error(" Invalid username or password")

                        else:
                            st.error(f" Server error: {response.text}")

                    except requests.exceptions.ConnectionError:
                        st.error(" Cannot connect to backend.\n\n👉 Make sure Flask server is running")

                    except requests.exceptions.Timeout:
                        st.error(" Request timed out")

                    except Exception as e:
                        st.error(f" Unexpected error: {e}")

                else:
                    st.warning("Please enter both username and password.")

        # ================= REGISTER =================
        else:
            username = st.text_input("Username", placeholder="Choose a username")
            password = st.text_input("Password", type="password", placeholder="Choose a password")
            confirm  = st.text_input("Confirm Password", type="password", placeholder="Confirm password")
            role     = st.selectbox("Role", ["admin", "superadmin"])

            if st.button("Register Account →", use_container_width=True):
                if not username or not password:
                    st.error("All fields are required")

                elif password != confirm:
                    st.error("Passwords do not match")

                else:
                    try:
                        response = st.session_state.s.post(
                            f"{API}/Auth/register",
                            json={
                                "username": username,
                                "password": password,
                                "role": role
                            },
                            timeout=5
                        )

                        if response.status_code == 200:
                            st.success(" Registration successful! Please sign in.")
                            time.sleep(1)
                            st.rerun()

                        else:
                            st.error(f" {response.text}")

                    except requests.exceptions.ConnectionError:
                        st.error(" Cannot connect to backend")

                    except Exception as e:
                        st.error(f" Error: {e}")

    st.stop()

# ─── SIDEBAR ─────────────────────────────────────────
with st.sidebar:
    uname = st.session_state.user.get('username', 'User')
    role  = st.session_state.user.get('role', 'admin')
    uid   = st.session_state.user.get('id', '--')
    initials = uname[:2].upper()

    st.markdown(f"""
    <div class="profile-card">
        <div class="avatar">{initials}</div>
        <div class="profile-name">{uname}</div>
        <div class="role-badge">{role.upper()}</div>
        <div class="emp-id">ID: {uid}</div>
    </div>
    <div class="nav-sep">Navigation</div>
    """, unsafe_allow_html=True)

    menu = st.radio("", ["Dashboard", "Employees", "Departments", "Attendance", "Salary"], index=0)
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("⎋  Sign Out", use_container_width=True):
        st.session_state.clear()
        st.rerun()

# ─── AUTO REFRESH ─────────────────────────────────────
if "last_refresh" not in st.session_state:
    st.session_state.last_refresh = time.time()
if menu == "Dashboard" and time.time() - st.session_state.last_refresh > 15:
    st.session_state.last_refresh = time.time()
    st.rerun()

today_str = date.today().strftime("%d %b %Y")

# ════════════════════════════════════════════════════
# DASHBOARD  (with HD logic + Tab navigation)
# ════════════════════════════════════════════════════
if menu == "Dashboard":
    st.markdown(f"""
    <div class="page-header">
        <div>
            <div class="page-title">Executive Dashboard</div>
            <div class="page-subtitle">Real-time organizational performance metrics</div>
        </div>
        <div class="page-date">{today_str}</div>
    </div>
    """, unsafe_allow_html=True)

    employees = safe(st.session_state.s.get(f"{API}/employee/get/all", headers={"Cache-Control": "no-cache"}))
    if not employees:
        st.warning("No employee data available.")
        st.stop()

    summary_res = st.session_state.s.get(f"{API}/attendance/today/summary", headers={"Cache-Control": "no-cache"})
    summary_data = summary_res.json().get("data", {}) if summary_res.status_code == 200 else {}

    # ── HD Logic: present = P + L + HD (HD counts as half) ──────────────────
    present_full = summary_data.get("present", 0)   # P + L
    half_day     = summary_data.get("half_day", 0)  # HD count from API (if available)

    # Fallback: calculate from attendance list if summary doesn't have HD
    attendance_res  = st.session_state.s.get(f"{API}/attendance/today")
    attendance_data = {}
    if attendance_res.status_code == 200:
        for att in attendance_res.json().get("data", []):
            attendance_data[att.get("employee_id")] = att.get("status", "A")

    # Count statuses manually for accuracy
    status_counts = {"P": 0, "L": 0, "HD": 0, "A": 0}
    for emp in employees:
        status = attendance_data.get(emp.get("id"), "A")
        if status in status_counts:
            status_counts[status] += 1
        else:
            status_counts["A"] += 1

    present_today  = status_counts["P"] + status_counts["L"]   # Full present
    half_day_count = status_counts["HD"]                        # Half day
    absent_today   = status_counts["A"]                         # Fully absent

    total_employees = len(employees)
    total_salary    = sum(e.get("salary", 0) for e in employees)
    avg_salary      = total_salary / total_employees if total_employees > 0 else 0

    # Effective present = full present + 0.5 × half_day
    effective_present  = present_today + (half_day_count * 0.5)
    attendance_rate    = (effective_present / total_employees * 100) if total_employees > 0 else 0

    # ── KPI Cards ────────────────────────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)
    cards = [
        (c1, "👥", "Total Workforce",  str(total_employees),             "Active employees",                   "var(--accent1)"),
        (c2, "✅", "Present Today",    str(present_today),               f"{(present_today/total_employees*100) if total_employees else 0:.1f}% full day", "var(--green)"),
        (c3, "🌓", "Half Day",         str(half_day_count),              "HD employees (0.5×)",                "var(--amber)"),
        (c4, "❌", "Absent Today",     str(absent_today),                f"{(absent_today/total_employees*100) if total_employees else 0:.1f}% absent",  "var(--red)"),
        (c5, "💰", "Monthly Budget",   f"₹{total_salary:,.0f}",          f"Avg ₹{avg_salary:,.0f}",             "var(--purple, #8b5cf6)"),
    ]
    for col, icon, label, value, sub, color in cards:
        with col:
            st.markdown(f"""
            <div class="kpi-card" style="--accent-color:{color}">
                <div class="kpi-icon">{icon}</div>
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
                <div class="kpi-sub">{sub}</div>
            </div>
            """, unsafe_allow_html=True)

    # Effective attendance rate bar
    st.markdown(f"""
    <div style="margin:12px 0 20px 0; background:var(--card,#1e293b); border-radius:10px; padding:14px 20px;">
        <div style="display:flex;justify-content:space-between;font-size:13px;color:var(--muted,#94a3b8);margin-bottom:6px;">
            <span>Effective Attendance Rate <span style="font-size:11px;">(P + L + 0.5×HD)</span></span>
            <span style="color:var(--text,#f1f5f9);font-weight:700;">{attendance_rate:.1f}%</span>
        </div>
        <div class="progress-bar" style="height:8px;">
            <div class="progress-fill" style="width:{attendance_rate}%;background:linear-gradient(90deg,#10b981,#3b82f6);"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── TAB NAVIGATION ───────────────────────────────────────────────────────
    tab1, tab2, tab3 = st.tabs(["📊 Overview", "🏢 Department", "📈 Analytics"])

    # ─────────────── TAB 1: OVERVIEW ─────────────────────────────────────────
    with tab1:
        st.markdown('<div class="section-title">Today\'s Attendance Breakdown</div>', unsafe_allow_html=True)

        CHART_LAYOUT = dict(
            plot_bgcolor  = "rgba(255,255,255,0)",
            paper_bgcolor = "rgba(255,255,255,0)",
            font_color    = "#94a3b8",
            font_family   = "Plus Jakarta Sans, sans-serif",
            title_font_color = "#f1f5f9",
            margin        = dict(l=10, r=10, t=50, b=10),
            height        = 360,
        )

        ch1, ch2 = st.columns(2)
        with ch1:
            # Donut with HD slice
            fig1 = go.Figure(data=[go.Pie(
                labels=["Present (Full)", "Half Day", "Absent"],
                values=[present_today, half_day_count, absent_today],
                marker_colors=["#10b981", "#f59e0b", "#ef4444"],
                hole=0.55,
                textinfo="label+percent",
                textfont=dict(color="white", size=12)
            )])
            fig1.update_layout(title="<b>Attendance Distribution</b>", **CHART_LAYOUT)
            st.plotly_chart(fig1, use_container_width=True)

        with ch2:
            # Status bar
            fig2 = go.Figure()
            fig2.add_trace(go.Bar(
                name="Present", x=["Today"], y=[present_today],
                marker_color="#10b981", text=[present_today], textposition="auto"
            ))
            fig2.add_trace(go.Bar(
                name="Half Day", x=["Today"], y=[half_day_count],
                marker_color="#f59e0b", text=[half_day_count], textposition="auto"
            ))
            fig2.add_trace(go.Bar(
                name="Absent", x=["Today"], y=[absent_today],
                marker_color="#ef4444", text=[absent_today], textposition="auto"
            ))
            fig2.update_layout(
                title="<b>Status Summary</b>", barmode="stack",
                **CHART_LAYOUT
            )
            st.plotly_chart(fig2, use_container_width=True)

        # Employee attendance detail table
        st.markdown('<div class="section-title">Employee Status</div>', unsafe_allow_html=True)
        STATUS_BADGE = {
            "P":  ('<span style="background:#10b981;color:#fff;padding:2px 10px;border-radius:12px;font-size:12px;">✅ Present</span>'),
            "L":  ('<span style="background:#3b82f6;color:#fff;padding:2px 10px;border-radius:12px;font-size:12px;">🏖️ Leave</span>'),
            "HD": ('<span style="background:#f59e0b;color:#fff;padding:2px 10px;border-radius:12px;font-size:12px;">🌓 Half Day</span>'),
            "A":  ('<span style="background:#ef4444;color:#fff;padding:2px 10px;border-radius:12px;font-size:12px;">❌ Absent</span>'),
        }
        rows_html = ""
        for emp in employees:
            status = attendance_data.get(emp.get("id"), "A")
            badge  = STATUS_BADGE.get(status, STATUS_BADGE["A"])
            rows_html += f"""
            <tr>
                <td style="padding:10px 14px;">{emp.get('name','—')}</td>
                <td style="padding:10px 14px;">{emp.get('department','—')}</td>
                <td style="padding:10px 14px;">{emp.get('designation','—')}</td>
                <td style="padding:10px 14px;">{badge}</td>
            </tr>"""

        st.markdown(f"""
        <div style="overflow-x:auto;border-radius:12px;border:1px solid rgba(255,255,255,0.07);">
        <table style="width:100%;border-collapse:collapse;font-size:13px;">
            <thead>
                <tr style="background:rgba(255,255,255,0.05);color:#94a3b8;text-transform:uppercase;font-size:11px;letter-spacing:1px;">
                    <th style="padding:12px 14px;text-align:left;">Name</th>
                    <th style="padding:12px 14px;text-align:left;">Department</th>
                    <th style="padding:12px 14px;text-align:left;">Designation</th>
                    <th style="padding:12px 14px;text-align:left;">Status</th>
                </tr>
            </thead>
            <tbody style="color:var(--text,#f1f5f9);">{rows_html}</tbody>
        </table>
        </div>
        """, unsafe_allow_html=True)

    # ─────────────── TAB 2: DEPARTMENT ───────────────────────────────────────
    with tab2:
        st.markdown('<div class="section-title">Department Performance</div>', unsafe_allow_html=True)

        dept_summary = {}
        for emp in employees:
            dept = emp.get("department", "Unknown")
            if dept not in dept_summary:
                dept_summary[dept] = {"present": 0, "half_day": 0, "absent": 0, "total": 0}
            dept_summary[dept]["total"] += 1
            status = attendance_data.get(emp.get("id"), "A")
            if status in ["P", "L"]:
                dept_summary[dept]["present"] += 1
            elif status == "HD":
                dept_summary[dept]["half_day"] += 1
            else:
                dept_summary[dept]["absent"] += 1

        dept_cols = st.columns(3)
        for idx, (dept, data) in enumerate(list(dept_summary.items())[:6]):
            with dept_cols[idx % 3]:
                effective = data["present"] + data["half_day"] * 0.5
                rate = (effective / data["total"] * 100) if data["total"] > 0 else 0
                st.markdown(f"""
                <div class="dept-card">
                    <div class="dept-name">{dept}</div>
                    <div style="display:flex;justify-content:space-between;font-size:12px;color:var(--muted,#94a3b8);margin-bottom:4px;">
                        <span>Effective Attendance</span>
                        <span style="color:var(--text,#f1f5f9);font-weight:700;">{rate:.1f}%</span>
                    </div>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width:{rate}%;background:linear-gradient(90deg,#10b981,#3b82f6);"></div>
                    </div>
                    <div class="dept-stats">
                        <div><div class="dept-stat-label">Present</div><div class="dept-stat-value">{data['present']}</div></div>
                        <div><div class="dept-stat-label">Half Day</div><div class="dept-stat-value" style="color:#f59e0b;">{data['half_day']}</div></div>
                        <div><div class="dept-stat-label">Absent</div><div class="dept-stat-value" style="color:#ef4444;">{data['absent']}</div></div>
                        <div><div class="dept-stat-label">Total</div><div class="dept-stat-value">{data['total']}</div></div>
                    </div>
                </div><br>
                """, unsafe_allow_html=True)

        # Dept grouped bar chart with HD
        st.markdown('<div class="section-title">Department Chart</div>', unsafe_allow_html=True)
        dept_df = pd.DataFrame([{
            "Department": d,
            "Present":  s["present"],
            "Half Day": s["half_day"],
            "Absent":   s["absent"],
        } for d, s in dept_summary.items()])

        if not dept_df.empty:
            CHART_LAYOUT_DEPT = dict(
                plot_bgcolor="rgba(255,255,255,0)", paper_bgcolor="rgba(255,255,255,0)",
                font_color="#94a3b8", font_family="Plus Jakarta Sans, sans-serif",
                title_font_color="#f1f5f9", margin=dict(l=10, r=10, t=50, b=10), height=360,
            )
            fig_dept = go.Figure()
            fig_dept.add_trace(go.Bar(name="Present",  x=dept_df["Department"], y=dept_df["Present"],  marker_color="#10b981"))
            fig_dept.add_trace(go.Bar(name="Half Day", x=dept_df["Department"], y=dept_df["Half Day"], marker_color="#f59e0b"))
            fig_dept.add_trace(go.Bar(name="Absent",   x=dept_df["Department"], y=dept_df["Absent"],   marker_color="#ef4444"))
            fig_dept.update_layout(title="<b>Dept-wise Attendance (P / HD / A)</b>",
                                   barmode="group", xaxis_tickangle=-30, **CHART_LAYOUT_DEPT)
            st.plotly_chart(fig_dept, use_container_width=True)

    # ─────────────── TAB 3: ANALYTICS ────────────────────────────────────────
    with tab3:
        st.markdown('<div class="section-title">Salary & Workforce Analytics</div>', unsafe_allow_html=True)

        CHART_LAYOUT_AN = dict(
            plot_bgcolor="rgba(255,255,255,0)", paper_bgcolor="rgba(255,255,255,0)",
            font_color="#94a3b8", font_family="Plus Jakarta Sans, sans-serif",
            title_font_color="#f1f5f9", margin=dict(l=10, r=10, t=50, b=10), height=360,
        )

        emp_all = safe(st.session_state.s.get(f"{API}/employee/get/all"))
        if emp_all:
            df_all = pd.DataFrame(emp_all)

            ch3, ch4 = st.columns(2)
            with ch3:
                dept_counts = df_all["department"].value_counts()
                fig3 = px.bar(x=dept_counts.index, y=dept_counts.values,
                             title="<b>Employees by Department</b>",
                             color_discrete_sequence=["#3b82f6"],
                             labels={"x": "Department", "y": "Count"})
                fig3.update_layout(**CHART_LAYOUT_AN)
                st.plotly_chart(fig3, use_container_width=True)

            with ch4:
                dept_sal = {}
                for emp in emp_all:
                    dept = emp.get("department", "Unknown")
                    dept_sal.setdefault(dept, []).append(emp.get("salary", 0))
                summary_df = pd.DataFrame([
                    {"Department": d, "Average Salary": sum(s) / len(s)}
                    for d, s in dept_sal.items()
                ])
                fig4 = px.bar(summary_df, x="Department", y="Average Salary",
                             title="<b>Average Salary by Department</b>",
                             color_discrete_sequence=["#8b5cf6"],
                             text_auto=".2s")
                fig4.update_layout(**CHART_LAYOUT_AN)
                st.plotly_chart(fig4, use_container_width=True)

            ch5, ch6 = st.columns(2)
            with ch5:
                fig5 = px.histogram(df_all, x="salary", title="<b>Salary Distribution</b>",
                                    color_discrete_sequence=["#06b6d4"], nbins=20)
                fig5.update_layout(**CHART_LAYOUT_AN)
                st.plotly_chart(fig5, use_container_width=True)

            with ch6:
                # Gender / designation breakdown (if column exists)
                if "designation" in df_all.columns:
                    desig_counts = df_all["designation"].value_counts()
                    fig6 = go.Figure(data=[go.Pie(
                        labels=desig_counts.index,
                        values=desig_counts.values,
                        hole=0.45,
                        textinfo="label+percent",
                        textfont=dict(color="white", size=11)
                    )])
                    fig6.update_layout(title="<b>Designation Breakdown</b>", **CHART_LAYOUT_AN)
                    st.plotly_chart(fig6, use_container_width=True)
        else:
            st.info("Employee data unavailable for analytics.")
# ════════════════════════════════════════════════════
# EMPLOYEES
# ════════════════════════════════════════════════════

elif menu == "Employees":

    st.markdown(f"""
    <div class="page-header">
        <div>
            <div class="page-title">Employee Management</div>
            <div class="page-subtitle">
                Manage employee records professionally
            </div>
        </div>
        <div class="page-date"> {today_str}</div>
    </div>
    """, unsafe_allow_html=True)

    tabs = st.tabs([
        " All Employees",
        "Add Employee",
        " Search",
        " Update Employee",
        " Delete Employee"
    ])

    # ════════════════════════════════════════════════
    # ALL EMPLOYEES
    # ════════════════════════════════════════════════
    with tabs[0]:

        data = safe(
            st.session_state.s.get(
                f"{API}/employee/get/all"
            )
        )

        if data:

            df = pd.DataFrame(data)

            # Session State
            if "emp_page" not in st.session_state:
                st.session_state.emp_page = 1

            # Search + Rows
            col1, col2 = st.columns([3, 1])

            with col1:
                search = st.text_input(
                    "🔍 Search Employee",
                    placeholder="Search by name or department"
                )

            with col2:
                per_page = st.selectbox(
                    "Rows",
                    [5, 10, 20, 50],
                    index=1
                )

            # Filter Data
            if search:

                mask = (
                    df["name"].astype(str).str.contains(
                        search,
                        case=False,
                        na=False
                    )
                    |
                    df["department"].astype(str).str.contains(
                        search,
                        case=False,
                        na=False
                    )
                )

                df_filtered = df[mask].reset_index(drop=True)

            else:
                df_filtered = df.reset_index(drop=True)

            # Pagination
            total_rows = len(df_filtered)

            total_pages = max(
                1,
                (total_rows + per_page - 1) // per_page
            )

            # Fix page issue
            if st.session_state.emp_page > total_pages:
                st.session_state.emp_page = total_pages

            if st.session_state.emp_page < 1:
                st.session_state.emp_page = 1

            page = st.session_state.emp_page

            start = (page - 1) * per_page
            end = start + per_page

            # Employee Table
            st.dataframe(
                df_filtered.iloc[start:end],
                use_container_width=True,
                hide_index=True
            )

            # Info Box
            st.markdown(f"""
            <div style="
                margin-top:10px;
                padding:12px;
                border-radius:12px;
                background:#111827;
                border:1px solid #374151;
                color:white;
                font-size:14px;
                text-align:center;
            ">
                Showing
                <b>{min(start+1,total_rows)}</b>
                to
                <b>{min(end,total_rows)}</b>
                of
                <b>{total_rows}</b>
                employees
            </div>
            """, unsafe_allow_html=True)

            # Pagination Buttons
            st.markdown("<br>", unsafe_allow_html=True)

            p1, p2, p3 = st.columns([1, 2, 1])

            with p1:

                if st.button(
                    "⬅ Previous",
                    disabled=(page == 1),
                    use_container_width=True
                ):
                    st.session_state.emp_page -= 1
                    st.rerun()

            with p3:

                if st.button(
                    "Next ➡",
                    disabled=(page == total_pages),
                    use_container_width=True
                ):
                    st.session_state.emp_page += 1
                    st.rerun()

            with p2:

                st.markdown(f"""
                <div style="
                    text-align:center;
                    padding-top:8px;
                    font-size:15px;
                    font-weight:600;
                    color:white;
                ">
                    Page {page} of {total_pages}
                </div>
                """, unsafe_allow_html=True)

        else:
            st.info("No employees found.")

    # ════════════════════════════════════════════════
    # ADD EMPLOYEE
    # ════════════════════════════════════════════════
    with tabs[1]:

        departments = safe(
            st.session_state.s.get(
                f"{API}/department/all"
            )
        )

        dept_names = [
            d["name"] for d in departments
        ] if departments else []

        col1, col2 = st.columns(2)

        with col1:

            name = st.text_input(" Full Name")
            email = st.text_input(" Email Address")
            city = st.text_input("City")

        with col2:

            salary = st.number_input(
                " Salary",
                min_value=0,
                step=1000
            )

            department = (
                st.selectbox(
                    " Department",
                    dept_names
                )
                if dept_names
                else st.text_input("Department")
            )

        if st.button(
            " Add Employee",
            use_container_width=True
        ):

            if not all([
                name,
                email,
                city,
                department
            ]):

                st.warning(
                    " Please fill all fields."
                )

            else:

                payload = {
                    "name": name,
                    "city": city,
                    "email": email,
                    "salary": int(salary),
                    "department": department
                }

                try:

                    res = st.session_state.s.post(
                        f"{API}/employee/add_emp",
                        json=payload,
                        headers={
                            "Connection": "close"
                        },
                        timeout=10
                    )

                    if res.status_code in [200, 201]:

                        st.success(
                            " Employee added successfully."
                        )

                        st.balloons()

                        st.rerun()

                    else:

                        st.error(
                            f" Failed ({res.status_code})"
                        )

                except requests.exceptions.ConnectionError:

                    st.error(
                        " Flask server is not running."
                    )

                except requests.exceptions.Timeout:

                    st.error(
                        "⏱ Request timed out."
                    )

                except Exception as e:

                    st.error(f" {e}")

    # ════════════════════════════════════════════════
    # SEARCH EMPLOYEE
    # ════════════════════════════════════════════════
    with tabs[2]:

        term = st.text_input(
            " Enter employee name"
        )

        if st.button("Search Employee"):

            if term:

                results = safe(
                    st.session_state.s.get(
                        f"{API}/employee/search/{term}"
                    )
                )

                if results:

                    st.success(
                        f"{len(results)} employee(s) found."
                    )

                    st.dataframe(
                        pd.DataFrame(results),
                        use_container_width=True,
                        hide_index=True
                    )

                else:

                    st.warning(
                        " No employee found."
                    )

            else:

                st.warning(
                    " Please enter employee name."
                )

    # ════════════════════════════════════════════════
    # UPDATE EMPLOYEE
    # ════════════════════════════════════════════════
    with tabs[3]:

        st.subheader(
            " Update Employee Details"
        )

        emp_id = st.number_input(
            "Enter Employee ID",
            min_value=1,
            step=1,
            key="update_employee_id"
        )

        # Fetch Button
        if st.button(
            "Fetch Employee Data",
            use_container_width=True
        ):

            try:

                response = st.session_state.s.get(
                    f"{API}/employee/get/{emp_id}",
                    timeout=10
                )

                if response.status_code == 200:

                    emp_data = response.json().get(
                        "data"
                    )

                    if emp_data:

                        st.session_state.employee_data = emp_data

                        st.success(
                            " Employee data loaded successfully."
                        )

                    else:

                        st.warning(
                            " Employee not found."
                        )

                else:

                    st.error(
                        " Failed to fetch employee data."
                    )

            except Exception as e:

                st.error(f" {e}")

        # Show Employee Data
        if "employee_data" in st.session_state:

            emp = st.session_state.employee_data

            st.markdown("---")

            col1, col2 = st.columns(2)

            with col1:

                upd_name = st.text_input(
                    " Name",
                    value=emp.get("name", "")
                )

                upd_email = st.text_input(
                    " Email",
                    value=emp.get("email", "")
                )

                upd_city = st.text_input(
                    " City",
                    value=emp.get("city", "")
                )

            with col2:

                upd_salary = st.number_input(
                    " Salary",
                    value=int(
                        emp.get("salary", 0)
                    ),
                    step=1000
                )

                upd_department = st.text_input(
                    " Department",
                    value=emp.get(
                        "department",
                        ""
                    )
                )

            # Save Changes
            if st.button(
                " Save Changes",
                use_container_width=True
            ):

                update_payload = {
                    "name": upd_name,
                    "email": upd_email,
                    "salary": int(upd_salary),
                    "department": upd_department,
                    "city": upd_city
                }

                try:

                    res = st.session_state.s.put(
                        f"{API}/employee/update/{emp_id}",
                        json=update_payload,
                        headers={
                            "Connection": "close"
                        },
                        timeout=10
                    )

                    if res.status_code in [200, 201]:

                        st.success(
                            " Employee updated successfully."
                        )

                        st.balloons()

                        del st.session_state.employee_data

                        st.rerun()

                    else:

                        st.error(
                            f" Failed ({res.status_code})"
                        )

                except Exception as e:

                    st.error(f" {e}")

    # ════════════════════════════════════════════════
    # DELETE EMPLOYEE
    # ════════════════════════════════════════════════
    with tabs[4]:

        st.subheader(
            " Delete Employee"
        )

        emp_id = st.number_input(
            "Enter Employee ID",
            min_value=1,
            step=1,
            key="delete_employee"
        )

        if st.button(
            "🗑️ Delete Employee",
            use_container_width=True
        ):

            try:

                res = st.session_state.s.delete(
                    f"{API}/employee/delete/{emp_id}",
                    headers={
                        "Connection": "close"
                    },
                    timeout=10
                )

                if res.status_code in [200, 201]:

                    st.success(
                        " Employee deleted successfully."
                    )

                    st.balloons()

                    st.rerun()

                else:

                    st.error(
                        f" Failed ({res.status_code})"
                    )

            except Exception as e:

                st.error(f" {e}")
# ════════════════════════════════════════════════════
# DEPARTMENTS PAGE
# ════════════════════════════════════════════════════

elif menu == "Departments":

    # ── Page Header ──────────────────────────────────
    st.markdown(f"""
    <div class="page-header">
        <div>
            <div class="page-title">Department Management</div>
            <div class="page-subtitle">Manage organizational departments</div>
        </div>
        <div class="page-date"> {today_str}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <style>
    .stTextInput input { border-radius: 10px !important; }
    .stSelectbox div[data-baseweb="select"] { border-radius: 10px !important; }
    </style>
    """, unsafe_allow_html=True)

    tabs = st.tabs([
        " All Departments",
        " Add Department",
        " Update Department",
        " Delete Department",
        " Search Department",
    ])

    # ── Helper: build DataFrame ───────────────────────
    def build_dept_df(data):
        df = pd.DataFrame(data)
        df = df.sort_values("id", ascending=False).reset_index(drop=True)
        df.insert(0, "Sr. No.", range(1, len(df) + 1))
        df = df.rename(columns={"name": "Department Name"})
        df = df.drop(columns=["id"])
        return df

    # ── Helper: HTML Table ────────────────────────────
    def show_dept_table(df):
        rows_html = ""
        for _, row in df.iterrows():
            sr  = int(row["Sr. No."])
            name = str(row["Department Name"])
            rows_html += (
                "<tr onmouseover=\"this.style.background='#1f2937'\" "
                "onmouseout=\"this.style.background='transparent'\">"
                "<td style='width:70px;text-align:center;color:#9ca3af;"
                "font-size:13px;padding:11px 8px;"
                "border-bottom:1px solid #1f2937;'>" + str(sr) + "</td>"
                "<td style='text-align:left;color:white;font-size:14px;"
                "font-weight:500;padding:11px 20px;"
                "border-bottom:1px solid #1f2937;'>" + name + "</td>"
                "</tr>"
            )

        html = (
            "<div style='border:1px solid #374151;border-radius:12px;"
            "overflow:hidden;margin-top:12px;'>"
            "<table style='width:100%;border-collapse:collapse;background:#111827;'>"
            "<thead>"
            "<tr style='background:#1f2937;'>"
            "<th style='width:70px;text-align:center;color:#6b7280;"
            "font-size:12px;font-weight:600;text-transform:uppercase;"
            "letter-spacing:0.05em;padding:13px 8px;"
            "border-bottom:2px solid #374151;'>Sr. No.</th>"
            "<th style='text-align:left;color:#6b7280;font-size:12px;"
            "font-weight:600;text-transform:uppercase;letter-spacing:0.05em;"
            "padding:13px 20px;border-bottom:2px solid #374151;'>"
            "Department Name</th>"
            "</tr>"
            "</thead>"
            "<tbody>" + rows_html + "</tbody>"
            "</table></div>"
        )

        st.markdown(html, unsafe_allow_html=True)

    # ════════════════════════════════════════════════
    # TAB 1 — ALL DEPARTMENTS
    # ════════════════════════════════════════════════
    with tabs[0]:
        try:
            data = safe(st.session_state.s.get(f"{API}/department/all"))

            if data:
                df_all = build_dept_df(data)

                if "dept_page" not in st.session_state:
                    st.session_state.dept_page = 1

                col1, col2 = st.columns([4, 1])
                with col1:
                    search = st.text_input(
                        " Search",
                        placeholder="Filter by department name...",
                        key="all_dept_search",
                    )
                with col2:
                    per_page = st.selectbox(
                        "Rows", [5, 10, 20, 50], index=1, key="dept_per_page"
                    )

                if search:
                    st.session_state.dept_page = 1

                # ── Filter ────────────────────────────
                if search.strip():
                    mask = df_all["Department Name"].astype(str).str.contains(
                        search.strip(), case=False, na=False
                    )
                    df_filtered = df_all[mask].reset_index(drop=True)
                    df_filtered["Sr. No."] = range(1, len(df_filtered) + 1)
                else:
                    df_filtered = df_all.copy()

                total_rows  = len(df_filtered)
                total_pages = max(1, (total_rows + per_page - 1) // per_page)

                st.session_state.dept_page = max(
                    1, min(st.session_state.dept_page, total_pages)
                )
                page  = st.session_state.dept_page
                start = (page - 1) * per_page
                end   = min(start + per_page, total_rows)

                page_df = df_filtered.iloc[start:end].reset_index(drop=True)
                page_df["Sr. No."] = range(start + 1, end + 1)

                # ── HTML Table ────────────────────────
                show_dept_table(page_df)

                # ── Info Bar ─────────────────────────
                st.markdown(f"""
                <div style="margin-top:10px;padding:10px 16px;border-radius:10px;
                            background:#111827;border:1px solid #374151;
                            color:#9ca3af;font-size:13px;text-align:center;">
                    Showing <b style="color:white">{start + 1}</b> –
                    <b style="color:white">{end}</b> of
                    <b style="color:white">{total_rows}</b> departments
                </div>
                """, unsafe_allow_html=True)

                # ── Pagination ────────────────────────
                if total_pages > 1:
                    st.markdown("<br>", unsafe_allow_html=True)
                    p1, p2, p3 = st.columns([1, 2, 1])

                    with p1:
                        if st.button("⬅ Previous", disabled=(page == 1),
                                     use_container_width=True, key="dept_prev"):
                            st.session_state.dept_page -= 1
                            st.rerun()
                    with p2:
                        st.markdown(f"""
                        <div style="text-align:center;padding-top:8px;
                                    font-size:14px;font-weight:600;color:white;">
                            Page {page} of {total_pages}
                        </div>
                        """, unsafe_allow_html=True)
                    with p3:
                        if st.button("Next ➡", disabled=(page == total_pages),
                                     use_container_width=True, key="dept_next"):
                            st.session_state.dept_page += 1
                            st.rerun()

            else:
                st.info("ℹ No departments found.")

        except Exception as e:
            st.error(f" Error loading departments: {e}")

    # ════════════════════════════════════════════════
    # TAB 2 — ADD DEPARTMENT
    # ════════════════════════════════════════════════
    with tabs[1]:

        st.subheader(" Create New Department")

        dept_name = st.text_input(
            " Department Name",
            placeholder="e.g. Human Resources",
            key="dept_name_input",
        )

        if st.button("Create Department", use_container_width=True, key="create_dept_btn"):

            if not dept_name.strip():
                st.warning(" Please enter a department name.")
            else:
                try:
                    res = st.session_state.s.post(
                        f"{API}/department/add_dept",
                        json={"name": dept_name.strip()},
                        headers={"Connection": "close"},
                        timeout=10,
                    )

                    if res.status_code in (200, 201):
                        st.success(
                            f" Department **{dept_name.strip()}** added successfully!"
                        )
                        st.balloons()
                        st.rerun()
                    elif res.status_code == 409:
                        st.error(
                            f" Department **{dept_name.strip()}** already exists."
                        )
                    else:
                        try:
                            body = res.json()
                            msg  = (
                                body.get("message")
                                or body.get("error")
                                or body.get("detail")
                                or "Something went wrong."
                            )
                        except Exception:
                            msg = f"Server returned status {res.status_code}."
                        st.error(f" {msg}")

                except requests.exceptions.ConnectionError:
                    st.error(" Cannot connect — Flask server is not running.")
                except requests.exceptions.Timeout:
                    st.error(" Request timed out. Please try again.")
                except Exception as e:
                    st.error(f" Unexpected error: {e}")

    # ════════════════════════════════════════════════
    # TAB 3 — UPDATE DEPARTMENT
    # ════════════════════════════════════════════════
    with tabs[2]:

        st.subheader(" Update Department")

        try:
            upd_data = safe(st.session_state.s.get(f"{API}/department/all"))

            if upd_data:
                # Dropdown: "ID — Name"
                dept_options = {
                    f"{d['id']} — {d['name']}": d for d in upd_data
                }

                selected_label = st.selectbox(
                    " Select Department to Update",
                    list(dept_options.keys()),
                    key="upd_dept_select",
                )

                selected_dept    = dept_options[selected_label]
                selected_dept_id = selected_dept["id"]
                selected_dept_nm = selected_dept["name"]

                upd_name = st.text_input(
                    "New Department Name",
                    value=selected_dept_nm,
                    placeholder="Enter new name...",
                    key="upd_dept_name",
                )

                if st.button(
                    "Update Department",
                    use_container_width=True,
                    key="upd_dept_btn",
                ):
                    if not upd_name.strip():
                        st.warning(" Department name cannot be empty.")
                    else:
                        try:
                            res = st.session_state.s.put(
                                f"{API}/department/update/{selected_dept_id}",
                                json={"name": upd_name.strip()},
                                headers={"Connection": "close"},
                                timeout=10,
                            )

                            if res.status_code == 200:
                                st.success(f" Department updated to **{upd_name.strip()}** successfully!")
                                st.rerun()
                            elif res.status_code == 409:
                                st.error(f" Department **{upd_name.strip()}** already exists.")
                            elif res.status_code == 404:
                                st.error(" Department not found.")
                            else:
                                try:
                                    body = res.json()
                                    msg  = (
                                        body.get("message")
                                        or body.get("error")
                                        or body.get("detail")
                                        or "Something went wrong."
                                    )
                                except Exception:
                                    msg = f"Server returned status {res.status_code}."
                                st.error(f" {msg}")

                        except requests.exceptions.ConnectionError:
                            st.error(" Cannot connect — Flask server is not running.")
                        except requests.exceptions.Timeout:
                            st.error(" Request timed out. Please try again.")
                        except Exception as e:
                            st.error(f" Unexpected error: {e}")

            else:
                st.info("ℹ No departments available to update.")

        except Exception as e:
            st.error(f" Error loading departments: {e}")

    # ════════════════════════════════════════════════
    # TAB 4 — DELETE DEPARTMENT
    # ════════════════════════════════════════════════
    with tabs[3]:

        st.subheader(" Delete Department")

        try:
            del_data = safe(st.session_state.s.get(f"{API}/department/all"))

            if del_data:
                del_options = {
                    f"{d['id']} — {d['name']}": d for d in del_data
                }

                del_label = st.selectbox(
                    " Select Department to Delete",
                    list(del_options.keys()),
                    key="del_dept_select",
                )

                del_dept     = del_options[del_label]
                del_dept_id  = del_dept["id"]
                del_dept_name = del_dept["name"]

                # ── Warning Card ──────────────────────
                st.markdown(
                    "<div style='margin-top:12px;padding:16px 20px;border-radius:12px;"
                    "background:#1c1008;border:1px solid #92400e;'>"
                    "<div style='color:#f59e0b;font-size:14px;font-weight:600;"
                    "margin-bottom:6px;'> Warning</div>"
                    "<div style='color:#d1d5db;font-size:14px;'>"
                    "You are about to delete department "
                    "<b style='color:white;'>" + del_dept_name + "</b>. "
                    "This action <b style='color:#f87171;'>cannot be undone</b>."
                    "</div></div>",
                    unsafe_allow_html=True,
                )

                st.markdown("<br>", unsafe_allow_html=True)

                if st.button(
                    " Confirm Delete",
                    use_container_width=True,
                    key="del_dept_btn",
                    type="primary",
                ):
                    try:
                        res = st.session_state.s.delete(
                            f"{API}/department/delete/{del_dept_id}",
                            headers={"Connection": "close"},
                            timeout=10,
                        )

                        # ── Debug: show raw response ──
                        st.code(
                            f"Status: {res.status_code}\nResponse: {res.text}",
                            language="json",
                        )

                        if res.status_code == 200:
                            st.success(f"Department **{del_dept_name}** deleted successfully!")
                            st.rerun()
                        elif res.status_code == 404:
                            st.error(" Department not found.")
                        elif res.status_code == 400:
                            try:
                                body = res.json()
                                msg  = body.get("message") or "Cannot delete this department."
                            except Exception:
                                msg = "Cannot delete this department."
                            st.warning(f" {msg}")
                        elif res.status_code == 403:
                            st.error(" You don't have permission to delete departments.")
                        elif res.status_code == 500:
                            try:
                                body = res.json()
                                msg  = body.get("message") or "Internal server error."
                            except Exception:
                                msg = "Internal server error."
                            st.error(f" Server Error: {msg}")
                        else:
                            try:
                                body = res.json()
                                msg  = (
                                    body.get("message")
                                    or body.get("error")
                                    or body.get("detail")
                                    or "Something went wrong."
                                )
                            except Exception:
                                msg = f"Server returned status {res.status_code}."
                            st.error(f" {msg}")

                    except requests.exceptions.ConnectionError:
                        st.error(" Cannot connect — Flask server is not running.")
                    except requests.exceptions.Timeout:
                        st.error(" Request timed out. Please try again.")
                    except Exception as e:
                        st.error(f" Unexpected error: {e}")

            else:
                st.info("ℹ No departments available to delete.")

        except Exception as e:
            st.error(f" Error loading departments: {e}")

    # ════════════════════════════════════════════════
    # TAB 5 — SEARCH DEPARTMENT
    # ════════════════════════════════════════════════
    with tabs[4]:

        st.subheader(" Search Department")

        search_dept = st.text_input(
            "Department Name",
            placeholder="Type department name to search...",
            key="search_dept_input",
        )

        if st.button("Search", use_container_width=True, key="search_dept_btn"):

            if not search_dept.strip():
                st.warning(" Please enter a department name to search.")
            else:
                try:
                    results = safe(
                        st.session_state.s.get(
                            f"{API}/department/search/{search_dept.strip()}"
                        )
                    )

                    if results:
                        search_df = build_dept_df(results)
                        search_df["Sr. No."] = range(1, len(search_df) + 1)

                        st.success(
                            f" {len(results)} department(s) found "
                            f"for **'{search_dept.strip()}'**"
                        )
                        show_dept_table(search_df)

                    else:
                        st.warning(
                            f" No department found matching "
                            f"**'{search_dept.strip()}'**."
                        )

                except Exception as e:
                    st.error(f" Search failed: {e}")
                    
                    
# ════════════════════════════════════════════════════
# DEPARTMENTS PAGE
# ════════════════════════════════════════════════════

elif menu == "Departments":

    # ── Page Header ──────────────────────────────────
    st.markdown(f"""
    <div class="page-header">
        <div>
            <div class="page-title">Department Management</div>
            <div class="page-subtitle">Manage organizational departments</div>
        </div>
        <div class="page-date"> {today_str}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <style>
    .stTextInput input { border-radius: 10px !important; }
    .stSelectbox div[data-baseweb="select"] { border-radius: 10px !important; }
    </style>
    """, unsafe_allow_html=True)

    tabs = st.tabs([
        " All Departments",
        " Add Department",
        " Update Department",
        " Delete Department",
        " Search Department",
    ])

    # ── Helper: build DataFrame ───────────────────────
    def build_dept_df(data):
        df = pd.DataFrame(data)
        df = df.sort_values("id", ascending=False).reset_index(drop=True)
        df.insert(0, "Sr. No.", range(1, len(df) + 1))
        df = df.rename(columns={"name": "Department Name"})
        df = df.drop(columns=["id"])
        return df

    # ── Helper: HTML Table ────────────────────────────
    def show_dept_table(df):
        rows_html = ""
        for _, row in df.iterrows():
            sr   = int(row["Sr. No."])
            name = str(row["Department Name"])
            rows_html += (
                "<tr onmouseover=\"this.style.background='#1f2937'\" "
                "onmouseout=\"this.style.background='transparent'\">"
                "<td style='width:70px;text-align:center;color:#9ca3af;"
                "font-size:13px;padding:11px 8px;"
                "border-bottom:1px solid #1f2937;'>" + str(sr) + "</td>"
                "<td style='text-align:left;color:white;font-size:14px;"
                "font-weight:500;padding:11px 20px;"
                "border-bottom:1px solid #1f2937;'>" + name + "</td>"
                "</tr>"
            )

        html = (
            "<div style='border:1px solid #374151;border-radius:12px;"
            "overflow:hidden;margin-top:12px;'>"
            "<table style='width:100%;border-collapse:collapse;background:#111827;'>"
            "<thead>"
            "<tr style='background:#1f2937;'>"
            "<th style='width:70px;text-align:center;color:#6b7280;"
            "font-size:12px;font-weight:600;text-transform:uppercase;"
            "letter-spacing:0.05em;padding:13px 8px;"
            "border-bottom:2px solid #374151;'>Sr. No.</th>"
            "<th style='text-align:left;color:#6b7280;font-size:12px;"
            "font-weight:600;text-transform:uppercase;letter-spacing:0.05em;"
            "padding:13px 20px;border-bottom:2px solid #374151;'>"
            "Department Name</th>"
            "</tr>"
            "</thead>"
            "<tbody>" + rows_html + "</tbody>"
            "</table></div>"
        )

        st.markdown(html, unsafe_allow_html=True)

    # ════════════════════════════════════════════════
    # TAB 1 — ALL DEPARTMENTS
    # ════════════════════════════════════════════════
    with tabs[0]:
        try:
            data = safe(st.session_state.s.get(f"{API}/department/all"))

            if data:
                df_all = build_dept_df(data)

                if "dept_page" not in st.session_state:
                    st.session_state.dept_page = 1

                col1, col2 = st.columns([4, 1])
                with col1:
                    search = st.text_input(
                        " Search",
                        placeholder="Filter by department name...",
                        key="all_dept_search",
                    )
                with col2:
                    per_page = st.selectbox(
                        "Rows", [5, 10, 20, 50], index=1, key="dept_per_page"
                    )

                if search:
                    st.session_state.dept_page = 1

                # ── Filter ────────────────────────────
                if search.strip():
                    mask = df_all["Department Name"].astype(str).str.contains(
                        search.strip(), case=False, na=False
                    )
                    df_filtered = df_all[mask].reset_index(drop=True)
                    df_filtered["Sr. No."] = range(1, len(df_filtered) + 1)
                else:
                    df_filtered = df_all.copy()

                total_rows  = len(df_filtered)
                total_pages = max(1, (total_rows + per_page - 1) // per_page)

                st.session_state.dept_page = max(
                    1, min(st.session_state.dept_page, total_pages)
                )
                page  = st.session_state.dept_page
                start = (page - 1) * per_page
                end   = min(start + per_page, total_rows)

                page_df = df_filtered.iloc[start:end].reset_index(drop=True)
                page_df["Sr. No."] = range(start + 1, end + 1)

                # ── Total Count Badge ─────────────────
                st.markdown(f"""
                <div style="display:flex;align-items:center;gap:10px;margin-bottom:8px;">
                    <span style="color:#9ca3af;font-size:13px;">Total Departments:</span>
                    <span style="background:#6366f1;color:white;font-size:12px;
                                 font-weight:700;padding:3px 10px;border-radius:20px;">
                        {total_rows}
                    </span>
                </div>
                """, unsafe_allow_html=True)

                # ── HTML Table ────────────────────────
                show_dept_table(page_df)

                # ── Info Bar ─────────────────────────
                st.markdown(f"""
                <div style="margin-top:10px;padding:10px 16px;border-radius:10px;
                            background:#111827;border:1px solid #374151;
                            color:#9ca3af;font-size:13px;text-align:center;">
                    Showing <b style="color:white">{start + 1}</b> –
                    <b style="color:white">{end}</b> of
                    <b style="color:white">{total_rows}</b> departments
                </div>
                """, unsafe_allow_html=True)

                # ── Pagination ────────────────────────
                if total_pages > 1:
                    st.markdown("<br>", unsafe_allow_html=True)
                    p1, p2, p3 = st.columns([1, 2, 1])

                    with p1:
                        if st.button("⬅ Previous", disabled=(page == 1),
                                     use_container_width=True, key="dept_prev"):
                            st.session_state.dept_page -= 1
                            st.rerun()
                    with p2:
                        st.markdown(f"""
                        <div style="text-align:center;padding-top:8px;
                                    font-size:14px;font-weight:600;color:white;">
                            Page {page} of {total_pages}
                        </div>
                        """, unsafe_allow_html=True)
                    with p3:
                        if st.button("Next ➡", disabled=(page == total_pages),
                                     use_container_width=True, key="dept_next"):
                            st.session_state.dept_page += 1
                            st.rerun()

            else:
                st.info("ℹ No departments found.")

        except Exception as e:
            st.error(f" Error loading departments: {e}")

    # ════════════════════════════════════════════════
    # TAB 2 — ADD DEPARTMENT
    # ════════════════════════════════════════════════
    with tabs[1]:

        st.subheader(" Create New Department")

        dept_name = st.text_input(
            " Department Name",
            placeholder="e.g. Human Resources",
            key="dept_name_input",
        )

        if st.button("Create Department", use_container_width=True, key="create_dept_btn"):

            if not dept_name.strip():
                st.warning(" Please enter a department name.")
            else:
                try:
                    res = st.session_state.s.post(
                        f"{API}/department/add_dept",
                        json={"name": dept_name.strip()},
                        headers={"Connection": "close"},
                        timeout=10,
                    )

                    if res.status_code in (200, 201):
                        st.markdown(f"""
                        <div style="padding:14px 18px;border-radius:10px;
                                    background:#10b98118;border:1px solid #10b98155;
                                    color:#10b981;font-size:14px;font-weight:500;margin:6px 0;">
                             &nbsp;Department <b>{dept_name.strip()}</b> added successfully!
                        </div>
                        """, unsafe_allow_html=True)
                        st.balloons()
                        st.rerun()

                    elif res.status_code == 409:
                        st.markdown(f"""
                        <div style="padding:14px 18px;border-radius:10px;
                                    background:#ef444418;border:1px solid #ef444455;
                                    color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                             &nbsp;Department <b>{dept_name.strip()}</b> already exists.
                        </div>
                        """, unsafe_allow_html=True)

                    else:
                        try:
                            body = res.json()
                            msg  = (
                                body.get("message")
                                or body.get("error")
                                or body.get("detail")
                                or "Something went wrong."
                            )
                        except Exception:
                            msg = f"Server returned status {res.status_code}."
                        st.markdown(f"""
                        <div style="padding:14px 18px;border-radius:10px;
                                    background:#ef444418;border:1px solid #ef444455;
                                    color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                             &nbsp;{msg}
                        </div>
                        """, unsafe_allow_html=True)

                except requests.exceptions.ConnectionError:
                    st.markdown("""
                    <div style="padding:14px 18px;border-radius:10px;
                                background:#ef444418;border:1px solid #ef444455;
                                color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                         &nbsp;<b>Connection failed</b> — Flask server is not running.
                    </div>
                    """, unsafe_allow_html=True)
                except requests.exceptions.Timeout:
                    st.markdown("""
                    <div style="padding:14px 18px;border-radius:10px;
                                background:#f59e0b18;border:1px solid #f59e0b55;
                                color:#f59e0b;font-size:14px;font-weight:500;margin:6px 0;">
                         &nbsp;<b>Request timed out.</b> Please try again.
                    </div>
                    """, unsafe_allow_html=True)
                except Exception as e:
                    st.markdown(f"""
                    <div style="padding:14px 18px;border-radius:10px;
                                background:#ef444418;border:1px solid #ef444455;
                                color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                         &nbsp;Unexpected error: {str(e)[:120]}
                    </div>
                    """, unsafe_allow_html=True)

    # ════════════════════════════════════════════════
    # TAB 3 — UPDATE DEPARTMENT
    # ════════════════════════════════════════════════
    with tabs[2]:

        st.subheader(" Update Department")

        try:
            upd_data = safe(st.session_state.s.get(f"{API}/department/all"))

            if upd_data:
                dept_options = {
                    f"{d['id']} — {d['name']}": d for d in upd_data
                }

                selected_label = st.selectbox(
                    "Select Department to Update",
                    list(dept_options.keys()),
                    key="upd_dept_select",
                )

                selected_dept    = dept_options[selected_label]
                selected_dept_id = selected_dept["id"]
                selected_dept_nm = selected_dept["name"]

                upd_name = st.text_input(
                    "New Department Name",
                    value=selected_dept_nm,
                    placeholder="Enter new name...",
                    key="upd_dept_name",
                )

                if st.button("Update Department", use_container_width=True, key="upd_dept_btn"):
                    if not upd_name.strip():
                        st.markdown("""
                        <div style="padding:14px 18px;border-radius:10px;
                                    background:#f59e0b18;border:1px solid #f59e0b55;
                                    color:#f59e0b;font-size:14px;font-weight:500;margin:6px 0;">
                             &nbsp;Department name cannot be empty.
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        try:
                            res = st.session_state.s.put(
                                f"{API}/department/update/{selected_dept_id}",
                                json={"name": upd_name.strip()},
                                headers={"Connection": "close"},
                                timeout=10,
                            )

                            if res.status_code == 200:
                                st.markdown(f"""
                                <div style="padding:14px 18px;border-radius:10px;
                                            background:#10b98118;border:1px solid #10b98155;
                                            color:#10b981;font-size:14px;font-weight:500;margin:6px 0;">
                                     &nbsp;Department updated to <b>{upd_name.strip()}</b> successfully!
                                </div>
                                """, unsafe_allow_html=True)
                                st.rerun()

                            elif res.status_code == 409:
                                st.markdown(f"""
                                <div style="padding:14px 18px;border-radius:10px;
                                            background:#ef444418;border:1px solid #ef444455;
                                            color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                                     &nbsp;Department <b>{upd_name.strip()}</b> already exists.
                                </div>
                                """, unsafe_allow_html=True)

                            elif res.status_code == 404:
                                st.markdown("""
                                <div style="padding:14px 18px;border-radius:10px;
                                            background:#ef444418;border:1px solid #ef444455;
                                            color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                                     &nbsp;Department not found.
                                </div>
                                """, unsafe_allow_html=True)

                            else:
                                try:
                                    body = res.json()
                                    msg  = (
                                        body.get("message")
                                        or body.get("error")
                                        or body.get("detail")
                                        or "Something went wrong."
                                    )
                                except Exception:
                                    msg = f"Server returned status {res.status_code}."
                                st.markdown(f"""
                                <div style="padding:14px 18px;border-radius:10px;
                                            background:#ef444418;border:1px solid #ef444455;
                                            color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                                    &nbsp;{msg}
                                </div>
                                """, unsafe_allow_html=True)

                        except requests.exceptions.ConnectionError:
                            st.markdown("""
                            <div style="padding:14px 18px;border-radius:10px;
                                        background:#ef444418;border:1px solid #ef444455;
                                        color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                                 &nbsp;<b>Connection failed</b> — Flask server is not running.
                            </div>
                            """, unsafe_allow_html=True)
                        except requests.exceptions.Timeout:
                            st.markdown("""
                            <div style="padding:14px 18px;border-radius:10px;
                                        background:#f59e0b18;border:1px solid #f59e0b55;
                                        color:#f59e0b;font-size:14px;font-weight:500;margin:6px 0;">
                                ⏱ &nbsp;<b>Request timed out.</b> Please try again.
                            </div>
                            """, unsafe_allow_html=True)
                        except Exception as e:
                            st.markdown(f"""
                            <div style="padding:14px 18px;border-radius:10px;
                                        background:#ef444418;border:1px solid #ef444455;
                                        color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                                 &nbsp;Unexpected error: {str(e)[:120]}
                            </div>
                            """, unsafe_allow_html=True)

            else:
                st.info("ℹNo departments available to update.")

        except Exception as e:
            st.error(f" Error loading departments: {e}")

    # ════════════════════════════════════════════════
    # TAB 4 — DELETE DEPARTMENT
    # ════════════════════════════════════════════════
    with tabs[3]:

        st.subheader(" Delete Department")

        try:
            del_data = safe(st.session_state.s.get(f"{API}/department/all"))

            if del_data:
                del_options = {
                    f"{d['id']} — {d['name']}": d for d in del_data
                }

                del_label = st.selectbox(
                    " Select Department to Delete",
                    list(del_options.keys()),
                    key="del_dept_select",
                )

                del_dept      = del_options[del_label]
                del_dept_id   = del_dept["id"]
                del_dept_name = del_dept["name"]

                st.markdown("<br>", unsafe_allow_html=True)

                if st.button(
                    " Confirm Delete",
                    use_container_width=True,
                    key="del_dept_btn",
                    type="primary",
                ):
                    try:
                        res = st.session_state.s.delete(
                            f"{API}/department/delete/{del_dept_id}",
                            headers={"Connection": "close"},
                            timeout=10,
                        )

                        if res.status_code == 200:
                            st.markdown(f"""
                            <div style="padding:14px 18px;border-radius:10px;
                                        background:#10b98118;border:1px solid #10b98155;
                                        color:#10b981;font-size:14px;font-weight:500;margin:6px 0;">
                                 &nbsp;Department <b>{del_dept_name}</b> deleted successfully!
                            </div>
                            """, unsafe_allow_html=True)
                            st.balloons()
                            st.rerun()

                        elif res.status_code == 404:
                            st.markdown("""
                            <div style="padding:14px 18px;border-radius:10px;
                                        background:#ef444418;border:1px solid #ef444455;
                                        color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                                 &nbsp;Department not found.
                            </div>
                            """, unsafe_allow_html=True)

                        elif res.status_code == 400:
                            try:
                                body = res.json()
                                msg  = body.get("message") or "Cannot delete this department."
                            except Exception:
                                msg = "Cannot delete this department."
                            st.markdown(f"""
                            <div style="padding:14px 18px;border-radius:10px;
                                        background:#f59e0b18;border:1px solid #f59e0b55;
                                        color:#f59e0b;font-size:14px;font-weight:500;margin:6px 0;">
                                 &nbsp;{msg}
                            </div>
                            """, unsafe_allow_html=True)

                        elif res.status_code == 403:
                            st.markdown("""
                            <div style="padding:14px 18px;border-radius:10px;
                                        background:#ef444418;border:1px solid #ef444455;
                                        color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                                 &nbsp;You don't have permission to delete departments.
                            </div>
                            """, unsafe_allow_html=True)

                        elif res.status_code == 500:
                            try:
                                body = res.json()
                                msg  = body.get("message") or "Internal server error."
                            except Exception:
                                msg = "Internal server error."
                            st.markdown(f"""
                            <div style="padding:14px 18px;border-radius:10px;
                                        background:#ef444418;border:1px solid #ef444455;
                                        color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                                 &nbsp;Server Error: {msg}
                            </div>
                            """, unsafe_allow_html=True)

                        else:
                            try:
                                body = res.json()
                                msg  = (
                                    body.get("message")
                                    or body.get("error")
                                    or body.get("detail")
                                    or "Something went wrong."
                                )
                            except Exception:
                                msg = f"Server returned status {res.status_code}."
                            st.markdown(f"""
                            <div style="padding:14px 18px;border-radius:10px;
                                        background:#ef444418;border:1px solid #ef444455;
                                        color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                                 &nbsp;{msg}
                            </div>
                            """, unsafe_allow_html=True)

                    except requests.exceptions.ConnectionError:
                        st.markdown("""
                        <div style="padding:14px 18px;border-radius:10px;
                                    background:#ef444418;border:1px solid #ef444455;
                                    color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                             &nbsp;<b>Connection failed</b> — Flask server is not running.
                        </div>
                        """, unsafe_allow_html=True)
                    except requests.exceptions.Timeout:
                        st.markdown("""
                        <div style="padding:14px 18px;border-radius:10px;
                                    background:#f59e0b18;border:1px solid #f59e0b55;
                                    color:#f59e0b;font-size:14px;font-weight:500;margin:6px 0;">
                             &nbsp;<b>Request timed out.</b> Please try again.
                        </div>
                        """, unsafe_allow_html=True)
                    except Exception as e:
                        st.markdown(f"""
                        <div style="padding:14px 18px;border-radius:10px;
                                    background:#ef444418;border:1px solid #ef444455;
                                    color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                             &nbsp;Unexpected error: {str(e)[:120]}
                        </div>
                        """, unsafe_allow_html=True)

            else:
                st.info("ℹ No departments available to delete.")

        except Exception as e:
            st.error(f" Error loading departments: {e}")

    # ════════════════════════════════════════════════
    # TAB 5 — SEARCH DEPARTMENT
    # ════════════════════════════════════════════════
    with tabs[4]:

        st.subheader(" Search Department")

        search_dept = st.text_input(
            "Department Name",
            placeholder="Type department name to search...",
            key="search_dept_input",
        )

        if st.button("Search", use_container_width=True, key="search_dept_btn"):

            if not search_dept.strip():
                st.markdown("""
                <div style="padding:14px 18px;border-radius:10px;
                            background:#f59e0b18;border:1px solid #f59e0b55;
                            color:#f59e0b;font-size:14px;font-weight:500;margin:6px 0;">
                     &nbsp;Please enter a department name to search.
                </div>
                """, unsafe_allow_html=True)
            else:
                try:
                    results = safe(
                        st.session_state.s.get(
                            f"{API}/department/search/{search_dept.strip()}"
                        )
                    )

                    if results:
                        search_df = build_dept_df(results)
                        search_df["Sr. No."] = range(1, len(search_df) + 1)

                        st.markdown(f"""
                        <div style="padding:14px 18px;border-radius:10px;
                                    background:#10b98118;border:1px solid #10b98155;
                                    color:#10b981;font-size:14px;font-weight:500;margin:6px 0;">
                             &nbsp;<b>{len(results)}</b> department(s) found for
                            '<b>{search_dept.strip()}</b>'
                        </div>
                        """, unsafe_allow_html=True)
                        show_dept_table(search_df)

                    else:
                        st.markdown(f"""
                        <div style="padding:14px 18px;border-radius:10px;
                                    background:#f59e0b18;border:1px solid #f59e0b55;
                                    color:#f59e0b;font-size:14px;font-weight:500;margin:6px 0;">
                             &nbsp;No department found matching '<b>{search_dept.strip()}</b>'.
                        </div>
                        """, unsafe_allow_html=True)

                except Exception as e:
                    st.markdown(f"""
                    <div style="padding:14px 18px;border-radius:10px;
                                background:#ef444418;border:1px solid #ef444455;
                                color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                         &nbsp;Search failed: {str(e)[:120]}
                    </div>
                    """, unsafe_allow_html=True)
# ═══════════════════════════════════════════════════
# ATTENDANCE PAGE
# ═══════════════════════════════════════════════════

elif menu == "Attendance":

    from datetime import datetime

    st.markdown(f"""
    <div class="page-header">
        <div>
            <div class="page-title">Attendance Management</div>
            <div class="page-subtitle">Mark and track daily attendance — {today_str}</div>
        </div>
        <div class="page-date"> {today_str}</div>
    </div>
    """, unsafe_allow_html=True)

    # ── Time-based Present Logic ─────────────────────
    def get_present_status():
        now  = datetime.now()
        hour = now.hour + now.minute / 60
        if hour < 9:
            return "P",  "before_office"
        elif hour <= 12:
            return "P",  "on_time"
        else:
            return "HD", "late"

    present_status, time_slot = get_present_status()

    BANNER = {
        "before_office": ("", "#6b7280", "Office hasn't started yet — marking will set Present"),
        "on_time":       ("", "#10b981", "On time (9:00 AM – 12:00 PM) — clicking Present will mark as Present"),
        "late":          ("", "#f59e0b", "Late arrival (after 12:00 PM) — clicking Present will mark as Half Day"),
    }

    STATUS_LABELS = {"P": "Present", "HD": "Half Day", "A": "Absent"}
    STATUS_COLORS = {"P": "#10b981", "HD": "#f59e0b",  "A": "#ef4444"}
    STATUS_ICONS  = {"P": "🟢",      "HD": "🟡",        "A": "🔴"}

    # ── Cached API Calls ─────────────────────────────
    @st.cache_data(ttl=10)
    def get_employees():
        return safe(st.session_state.s.get(f"{API}/employee/get/all"))

    @st.cache_data(ttl=10)
    def get_today_attendance():
        res = st.session_state.s.get(f"{API}/attendance/today")
        if res.status_code == 200:
            return {a["employee_id"]: a["status"] for a in res.json().get("data", [])}
        return {}

    employees   = get_employees()
    current_att = get_today_attendance()

    if not employees:
        st.warning(" No employees found.")
        st.stop()

    # ── Summary Cards ────────────────────────────────
    counts = {"P": 0, "HD": 0, "A": 0, "Not Marked": 0}
    for emp in employees:
        s = current_att.get(emp["id"])
        if s in counts:
            counts[s] += 1
        else:
            counts["Not Marked"] += 1

    # st.markdown("<br>", unsafe_allow_html=True)
    for col, (label, val, color) in zip(
        # st.columns(4),
        # [
        #     ("Present",    counts["P"],          "#10b981"),
        #     ("Half Day",   counts["HD"],         "#f59e0b"),
        #     ("Absent",     counts["A"],          "#ef4444"),
        #     ("Not Marked", counts["Not Marked"], "#6b7280"),
        # ]
    ):

        col.markdown(f"""
        <div style="background:#111827;border:1px solid #1f2937;
                    border-radius:12px;padding:16px 20px;text-align:center;">
            <div style="font-size:26px;font-weight:700;color:{color};">{val}</div>
            <div style="font-size:13px;color:#9ca3af;margin-top:4px;">{label}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Time Banner ──────────────────────────────────
    b_icon, b_color, b_msg = BANNER[time_slot]
    st.markdown(f"""
    <div style="padding:12px 18px;border-radius:10px;
                background:{b_color}18;border:1px solid {b_color}55;
                color:{b_color};font-size:14px;font-weight:500;margin-bottom:16px;">
        {b_icon} &nbsp;<b>{datetime.now().strftime('%I:%M %p')}</b>
        &nbsp;—&nbsp; {b_msg}
    </div>
    """, unsafe_allow_html=True)

    # ── Filters ──────────────────────────────────────
    f1, f2, f3 = st.columns([3, 2, 1])
    with f1:
        search = st.text_input(" Search Employee", placeholder="Name or department...", key="att_search")
    dept_list = sorted(set(e.get("department", "") for e in employees if e.get("department")))
    with f2:
        dept_filter = st.selectbox(" Department", ["All"] + dept_list, key="att_dept")
    with f3:
        status_filter = st.selectbox("Status", ["All", "Marked", "Not Marked"], key="att_status")

    # ── Filter Logic ─────────────────────────────────
    filtered = [
        emp for emp in employees
        if (not search.strip() or search.lower() in emp.get("name","").lower() or search.lower() in emp.get("department","").lower())
        and (dept_filter == "All" or emp.get("department") == dept_filter)
        and (status_filter == "All"
             or (status_filter == "Marked"     and emp["id"] in current_att)
             or (status_filter == "Not Marked" and emp["id"] not in current_att))
    ]

    # ── Pagination ────────────────────────────────────
    PER_PAGE = 10
    if "att_page" not in st.session_state:
        st.session_state.att_page = 1
    if search or dept_filter != "All" or status_filter != "All":
        st.session_state.att_page = 1

    total_rows  = len(filtered)
    total_pages = max(1, (total_rows + PER_PAGE - 1) // PER_PAGE)
    st.session_state.att_page = max(1, min(st.session_state.att_page, total_pages))
    page  = st.session_state.att_page
    start = (page - 1) * PER_PAGE
    end   = min(start + PER_PAGE, total_rows)

    # ── Table Header ─────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"""
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
        <div style="font-size:16px;font-weight:600;color:white;">👥 Employee Attendance</div>
        <div style="font-size:13px;color:#6b7280;">{total_rows} employee(s)</div>
    </div>
    """, unsafe_allow_html=True)

    h_cols = st.columns([0.5, 2.5, 2, 2, 1.2, 1.2])
    for col, lbl in zip(h_cols, ["#", "Employee", "Department", "Status", "Present", "Absent"]):
        col.markdown(
            f"<div style='color:#6b7280;font-size:12px;font-weight:600;"
            f"text-transform:uppercase;letter-spacing:0.05em;padding-bottom:4px;'>{lbl}</div>",
            unsafe_allow_html=True
        )
    st.markdown("<hr style='border-color:#1f2937;margin:0 0 6px 0;'>", unsafe_allow_html=True)

    # ════════════════════════════════════════════════
    # ── FIXED: mark_attendance with proper error handling
    # ════════════════════════════════════════════════
    def mark_attendance(emp_id, emp_name, status, already_marked):
        try:
            res = st.session_state.s.post(
                f"{API}/attendance/mark",
                json={"employee_id": emp_id, "status": status},
                timeout=10,
            )

            if res.status_code == 200:
                action = "updated to" if already_marked else "marked as"
                icon   = STATUS_ICONS[status]
                label  = STATUS_LABELS[status]
                time   = datetime.now().strftime('%I:%M %p')

                # ── Professional success toast per status ──
                if status == "P":
                    st.markdown(f"""
                    <div style="padding:14px 18px;border-radius:10px;
                                background:#10b98118;border:1px solid #10b98155;
                                color:#10b981;font-size:14px;font-weight:500;margin:6px 0;">
                        🟢 &nbsp;<b>{emp_name}</b> {action} <b>Present</b>
                        &nbsp;·&nbsp;  {time}
                    </div>
                    """, unsafe_allow_html=True)

                elif status == "HD":
                    st.markdown(f"""
                    <div style="padding:14px 18px;border-radius:10px;
                                background:#f59e0b18;border:1px solid #f59e0b55;
                                color:#f59e0b;font-size:14px;font-weight:500;margin:6px 0;">
                        🟡 &nbsp;<b>{emp_name}</b> {action} <b>Half Day</b>
                        &nbsp;·&nbsp;  {time}
                        &nbsp;·&nbsp; <span style="font-size:12px;opacity:0.85;">Late arrival recorded</span>
                    </div>
                    """, unsafe_allow_html=True)

                elif status == "A":
                    st.markdown(f"""
                    <div style="padding:14px 18px;border-radius:10px;
                                background:#ef444418;border:1px solid #ef444455;
                                color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                        🔴 &nbsp;<b>{emp_name}</b> {action} <b>Absent</b>
                        &nbsp;·&nbsp;  {time}
                    </div>
                    """, unsafe_allow_html=True)

                import time as _time
                _time.sleep(0.6)
                st.cache_data.clear()
                st.rerun()

            else:
                # ── FIXED: robust error message extraction ──
                error_msg = f"Server returned status {res.status_code}."
                try:
                    body = res.json()
                    # Try common API error keys
                    error_msg = (
                        body.get("message")
                        or body.get("error")
                        or body.get("detail")
                        or body.get("msg")
                        or error_msg
                    )
                except Exception:
                    # Response is not JSON — use raw text (truncated)
                    raw = res.text.strip()
                    if raw:
                        error_msg = raw[:120]

                st.markdown(f"""
                <div style="padding:14px 18px;border-radius:10px;
                            background:#ef444418;border:1px solid #ef444455;
                            color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                     &nbsp;Could not mark <b>{emp_name}</b>
                    &nbsp;·&nbsp; <span style="font-size:13px;opacity:0.85;">{error_msg}</span>
                </div>
                """, unsafe_allow_html=True)

        except requests.exceptions.ConnectionError:
            st.markdown(f"""
            <div style="padding:14px 18px;border-radius:10px;
                        background:#ef444418;border:1px solid #ef444455;
                        color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                🚫 &nbsp;<b>Connection failed</b> — Flask server is not running.
                &nbsp;Please start the backend and try again.
            </div>
            """, unsafe_allow_html=True)

        except requests.exceptions.Timeout:
            st.markdown(f"""
            <div style="padding:14px 18px;border-radius:10px;
                        background:#f59e0b18;border:1px solid #f59e0b55;
                        color:#f59e0b;font-size:14px;font-weight:500;margin:6px 0;">
                ⏱ &nbsp;<b>Request timed out</b> — Server took too long to respond.
                &nbsp;Please try again.
            </div>
            """, unsafe_allow_html=True)

        except Exception as ex:
            st.markdown(f"""
            <div style="padding:14px 18px;border-radius:10px;
                        background:#ef444418;border:1px solid #ef444455;
                        color:#ef4444;font-size:14px;font-weight:500;margin:6px 0;">
                 &nbsp;<b>Unexpected error</b> — {str(ex)[:120]}
            </div>
            """, unsafe_allow_html=True)

    # ── Rows ──────────────────────────────────────────
    if not filtered[start:end]:
        st.info("ℹ️ No employees match the current filter.")
    else:
        for i, emp in enumerate(filtered[start:end], start=start + 1):
            emp_id  = emp["id"]
            name    = emp.get("name", "—")
            dept    = emp.get("department", "—")
            marked  = current_att.get(emp_id)
            already = marked is not None

            c_no, c_name, c_dept, c_status, c_present, c_absent = st.columns([0.5, 2.5, 2, 2, 1.2, 1.2])

            c_no.markdown(
                f"<div style='padding-top:8px;color:#6b7280;font-size:13px;'>{i}</div>",
                unsafe_allow_html=True
            )
            c_name.markdown(
                f"<div style='padding-top:8px;font-weight:600;color:white;font-size:14px;'>{name}</div>",
                unsafe_allow_html=True
            )
            c_dept.markdown(
                f"<div style='padding-top:8px;color:#9ca3af;font-size:13px;'>{dept}</div>",
                unsafe_allow_html=True
            )

            if already:
                clr  = STATUS_COLORS[marked]
                icon = STATUS_ICONS[marked]
                lbl  = STATUS_LABELS[marked]
                c_status.markdown(f"""
                <div style='margin-top:4px;display:inline-block;
                            padding:4px 12px;border-radius:20px;
                            background:{clr}22;border:1px solid {clr}55;
                            color:{clr};font-size:13px;font-weight:600;'>
                    {icon} {lbl}
                </div>
                """, unsafe_allow_html=True)
            else:
                c_status.markdown(
                    "<div style='padding-top:8px;color:#6b7280;font-size:13px;'>— Not marked</div>",
                    unsafe_allow_html=True
                )

            p_label = f"🟢 {'Re-P' if already else 'Present'}"
            if c_present.button(p_label, key=f"present_{emp_id}", use_container_width=True):
                mark_attendance(emp_id, name, present_status, already)

            a_label = f"🔴 {'Re-A' if already else 'Absent'}"
            if c_absent.button(a_label, key=f"absent_{emp_id}", use_container_width=True):
                mark_attendance(emp_id, name, "A", already)

            st.markdown("<hr style='border-color:#1f2937;margin:4px 0;'>", unsafe_allow_html=True)

    # ── Info Bar ─────────────────────────────────────
    st.markdown(f"""
    <div style="margin-top:8px;padding:10px 16px;border-radius:10px;
                background:#111827;border:1px solid #374151;
                color:#9ca3af;font-size:13px;text-align:center;">
        Showing <b style="color:white">{start + 1}</b> –
        <b style="color:white">{end}</b> of
        <b style="color:white">{total_rows}</b> employees
    </div>
    """, unsafe_allow_html=True)

    # ── Pagination Buttons ────────────────────────────
    if total_pages > 1:
        st.markdown("<br>", unsafe_allow_html=True)
        p1, p2, p3 = st.columns([1, 2, 1])
        with p1:
            if st.button("⬅ Previous", disabled=(page == 1),
                         use_container_width=True, key="att_prev"):
                st.session_state.att_page -= 1
                st.rerun()
        with p2:
            st.markdown(f"""
            <div style="text-align:center;padding-top:8px;
                        font-size:14px;font-weight:600;color:white;">
                Page {page} of {total_pages}
            </div>
            """, unsafe_allow_html=True)
        with p3:
            if st.button("Next ➡", disabled=(page == total_pages),
                         use_container_width=True, key="att_next"):
                st.session_state.att_page += 1
                st.rerun()

elif menu == "Salary":
    st.markdown(f"""
    <div class="page-header">
        <div>
            <div class="page-title">Salary Management</div>
            <div class="page-subtitle">Calculate and manage employee compensation</div>
        </div>
        <div class="page-date"> {today_str}</div>
    </div>
    """, unsafe_allow_html=True)

    emp_id = st.number_input("Employee ID", min_value=1, step=1)
    if st.button("Calculate Salary →", use_container_width=False):
        
        # ── Employee Info fetch ──
        emp_res = st.session_state.s.get(f"{API}/employee/get/{emp_id}")
        emp_info = {}
        if emp_res.status_code == 200:
            emp_info = emp_res.json().get("data", {})

        # ── Salary fetch ──
        res = st.session_state.s.get(f"{API}/attendance/salary/{emp_id}")
        if res.status_code == 200:
            d = res.json().get("data", {})
            if d:
                st.markdown(f"""
                <div class="salary-card">
                    <div style="font-size:18px;font-weight:700;color:white;margin-bottom:4px;">
                        {emp_info.get('name', d.get('employee_name', 'Employee'))}
                    </div>
                    <div style="display:flex;gap:16px;margin-bottom:16px;">
                        <span style="font-size:12px;color:#9ca3af;">
                            🪪 ID: <b style="color:#e5e7eb;">{emp_id}</b>
                        </span>
                        <span style="font-size:12px;color:#9ca3af;">
                             Dept: <b style="color:#e5e7eb;">{emp_info.get('department', '—')}</b>
                        </span>
                        <span style="font-size:12px;color:#9ca3af;">
                             Code: <b style="color:#e5e7eb;">{emp_info.get('employee_code', '—')}</b>
                        </span>
                    </div>
                    <div class="salary-final">₹{d.get('final_salary', 0):,.0f}</div>
                    <div style="font-size:12px;color:var(--muted);margin-bottom:20px;font-family:var(--font-body);">Net Payable</div>
                    <div class="salary-row">
                        <span class="salary-row-label">Base Salary</span>
                        <span class="salary-row-value">₹{d.get('base_salary', 0):,.0f}</span>
                    </div>
                    <div class="salary-row">
                        <span class="salary-row-label">Salary Cut</span>
                        <span class="salary-row-value cut">− ₹{d.get('salary_cut', 0):,.0f}</span>
                    </div>
                    <div class="salary-row">
                        <span class="salary-row-label">Paid Leaves Used</span>
                        <span class="salary-row-value">{d.get('paid_leaves_used', 0)} / {d.get('paid_leaves_allowed', 0)}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)