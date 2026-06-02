"""
app.py  —  Streamlit Entry Point
─────────────────────────────────
Single-page app with custom sidebar navigation.
View modules live in frontend/views/ (NOT frontend/pages/) to avoid
Streamlit's automatic multipage discovery conflicting with our router.
"""

import os
import streamlit as st
import requests

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000/api")

st.set_page_config(
    page_title="AI Onboarding Copilot",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f2027 100%); }

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1e3a5f 0%, #0f172a 100%);
    border-right: 1px solid rgba(255,255,255,0.1);
}
section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }

.card {
    background: rgba(255,255,255,0.05);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 16px;
}
.metric-card {
    background: linear-gradient(135deg, rgba(46,134,171,0.3), rgba(30,58,95,0.5));
    border: 1px solid rgba(46,134,171,0.4);
    border-radius: 12px;
    padding: 20px;
    text-align: center;
}
.metric-value { font-size: 2.5rem; font-weight: 700; color: #60a5fa; }
.metric-label { font-size: 0.85rem; color: #94a3b8; margin-top: 4px; }

.hero {
    background: linear-gradient(135deg, #1e3a5f, #2e86ab);
    border-radius: 20px;
    padding: 40px;
    text-align: center;
    margin-bottom: 32px;
}
.hero h1 { color: white; font-size: 2.5rem; font-weight: 700; margin-bottom: 8px; }
.hero p { color: rgba(255,255,255,0.8); font-size: 1.1rem; }

.chat-user {
    background: linear-gradient(135deg, #2e86ab, #1e3a5f);
    color: white; border-radius: 16px 16px 4px 16px;
    padding: 12px 16px; margin: 8px 0; max-width: 75%;
}
.chat-bot {
    background: rgba(255,255,255,0.08);
    color: #e2e8f0; border-radius: 16px 16px 16px 4px;
    padding: 12px 16px; margin: 8px 0; max-width: 80%;
    border: 1px solid rgba(255,255,255,0.1);
}

.stButton>button {
    background: linear-gradient(135deg, #2e86ab, #1e3a5f) !important;
    color: white !important; border: none !important;
    border-radius: 8px !important; font-weight: 600 !important;
}
.stButton>button:hover { opacity: 0.9 !important; }

.stTextInput>div>div>input, .stTextArea>div>div>textarea, .stSelectbox>div>div>div {
    background: rgba(255,255,255,0.07) !important;
    border: 1px solid rgba(255,255,255,0.2) !important;
    border-radius: 8px !important; color: #e2e8f0 !important;
}

div[data-testid="stRadio"] > div {
    gap: 0.35rem;
}
div[data-testid="stRadio"] label {
    background: rgba(255,255,255,0.04);
    border-radius: 8px;
    padding: 0.45rem 0.75rem;
    border: 1px solid transparent;
}
div[data-testid="stRadio"] label:has(input:checked) {
    background: linear-gradient(135deg, rgba(46,134,171,0.45), rgba(30,58,95,0.6)) !important;
    border-color: rgba(96,165,250,0.5) !important;
}

h1, h2, h3 { color: #e2e8f0 !important; }
p, li, label { color: #94a3b8; }

/* ── Floating auth page (activated via inject_auth_page_styles) ─────────── */
.stApp:has(.auth-bg) section[data-testid="stSidebar"],
.stApp:has(.auth-bg) [data-testid="collapsedControl"] {
    display: none !important;
}
.stApp:has(.auth-bg) .main .block-container {
    max-width: 440px !important;
    margin: 0 auto !important;
    padding: 2.25rem 2rem 2.5rem !important;
    background: rgba(15, 23, 42, 0.82) !important;
    backdrop-filter: blur(24px) saturate(160%);
    -webkit-backdrop-filter: blur(24px) saturate(160%);
    border-radius: 28px !important;
    border: 1px solid rgba(148, 163, 184, 0.18) !important;
    box-shadow:
        0 32px 64px -16px rgba(0, 0, 0, 0.55),
        0 0 0 1px rgba(96, 165, 250, 0.08),
        inset 0 1px 0 rgba(255, 255, 255, 0.06) !important;
    animation: authFloat 5s ease-in-out infinite;
    position: relative;
    z-index: 2;
}
@keyframes authFloat {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-10px); }
}
.stApp:has(.auth-bg) .stApp {
    background: #0b1220 !important;
}
.stApp:has(.auth-bg) header[data-testid="stHeader"] {
    background: transparent !important;
}
.stApp:has(.auth-bg) [data-testid="stAppViewContainer"] > .main {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: calc(100vh - 4rem);
}
.auth-bg {
    position: fixed;
    inset: 0;
    z-index: 0;
    overflow: hidden;
    pointer-events: none;
}
.auth-bg .orb {
    position: absolute;
    border-radius: 50%;
    filter: blur(60px);
    opacity: 0.45;
    animation: orbDrift 14s ease-in-out infinite;
}
.auth-bg .orb-1 {
    width: 320px; height: 320px;
    background: #2e86ab;
    top: -80px; left: -60px;
}
.auth-bg .orb-2 {
    width: 280px; height: 280px;
    background: #6366f1;
    bottom: -60px; right: -40px;
    animation-delay: -4s;
}
.auth-bg .orb-3 {
    width: 200px; height: 200px;
    background: #10b981;
    top: 45%; left: 55%;
    animation-delay: -7s;
}
@keyframes orbDrift {
    0%, 100% { transform: translate(0, 0) scale(1); }
    33% { transform: translate(24px, -20px) scale(1.05); }
    66% { transform: translate(-16px, 16px) scale(0.95); }
}
.auth-brand {
    text-align: center;
    margin-bottom: 1.75rem;
}
.auth-brand .logo-ring {
    width: 72px; height: 72px;
    margin: 0 auto 1rem;
    border-radius: 50%;
    background: linear-gradient(135deg, #2e86ab, #6366f1);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 2rem;
    box-shadow: 0 12px 32px rgba(46, 134, 171, 0.45);
    animation: logoPulse 3s ease-in-out infinite;
}
@keyframes logoPulse {
    0%, 100% { box-shadow: 0 12px 32px rgba(46, 134, 171, 0.45); }
    50% { box-shadow: 0 16px 40px rgba(99, 102, 241, 0.55); }
}
.auth-brand h1 {
    font-size: 1.55rem !important;
    font-weight: 700 !important;
    color: #f1f5f9 !important;
    margin: 0 0 0.35rem !important;
    letter-spacing: -0.02em;
}
.auth-brand p {
    color: #94a3b8 !important;
    font-size: 0.9rem !important;
    margin: 0 !important;
}
.stApp:has(.auth-bg) div[data-testid="stTabs"] {
    background: rgba(255,255,255,0.04);
    border-radius: 14px;
    padding: 4px;
    border: 1px solid rgba(255,255,255,0.06);
}
.stApp:has(.auth-bg) div[data-testid="stTabs"] button {
    border-radius: 10px !important;
    font-weight: 600 !important;
}
.stApp:has(.auth-bg) div[data-testid="stTabs"] button[aria-selected="true"] {
    background: linear-gradient(135deg, #2e86ab, #1e3a5f) !important;
    color: white !important;
}
.stApp:has(.auth-bg) .stForm {
    border: none !important;
    padding: 0 !important;
}
.stApp:has(.auth-bg) .stTextInput label, .stApp:has(.auth-bg) .stSelectbox label {
    color: #cbd5e1 !important;
    font-size: 0.8rem !important;
    font-weight: 500 !important;
}
.stApp:has(.auth-bg) .stTextInput>div>div>input {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(148, 163, 184, 0.25) !important;
    border-radius: 12px !important;
    padding: 0.65rem 0.85rem !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
.stApp:has(.auth-bg) .stTextInput>div>div>input:focus {
    border-color: #60a5fa !important;
    box-shadow: 0 0 0 3px rgba(96, 165, 250, 0.2) !important;
}
.stApp:has(.auth-bg) .stButton>button[kind="primary"] {
    border-radius: 12px !important;
    padding: 0.65rem 1rem !important;
    font-size: 0.95rem !important;
    box-shadow: 0 8px 24px rgba(46, 134, 171, 0.35) !important;
    margin-top: 0.5rem !important;
}
.auth-footer {
    text-align: center;
    margin-top: 1.25rem;
    font-size: 0.75rem;
    color: #64748b;
}
</style>
""", unsafe_allow_html=True)


def init_state():
    defaults = {
        "token": None,
        "user_id": None,
        "user_name": None,
        "user_role": None,
        "user_dept": None,
        "chat_history": [],
        "page": "dashboard",
        "current_plan": None,
        "plan_name": None,
        "current_gap_report": None,
        "gap_name": None,
        "current_learning": None,
        "mentor_matches": None,
        "missing_skills_for_learning": [],
        "target_role_for_learning": "",
        "onboarding_pdf_bytes": None,
        "skill_pdf_bytes": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()


def api(method: str, endpoint: str, **kwargs):
    headers = kwargs.pop("headers", {})
    if st.session_state.get("token"):
        headers["Authorization"] = f"Bearer {st.session_state.token}"
    try:
        return getattr(requests, method)(
            f"{API_BASE}{endpoint}",
            headers=headers,
            timeout=30,
            **kwargs,
        )
    except requests.exceptions.ConnectionError:
        st.error(
            "Cannot connect to the API server. "
            "Start the backend: `python -m uvicorn main:app --port 8000`"
        )
        return None


def _api_error_detail(resp) -> str:
    if resp is None:
        return "No response from server."
    try:
        detail = resp.json().get("detail", "Request failed")
    except Exception:
        return resp.text or "Request failed"
    if isinstance(detail, list):
        return "; ".join(str(item.get("msg", item)) for item in detail)
    return str(detail)


def _complete_login(data: dict):
    st.session_state.token = data["access_token"]
    st.session_state.user_id = data["user_id"]
    st.session_state.user_name = data["name"]
    st.session_state.user_role = data["role"]
    st.session_state.user_dept = data.get("department") or "General"
    st.session_state.page = "dashboard"
    st.session_state.chat_history = []


def show_login():
    st.markdown("""
    <div class="auth-bg">
      <div class="orb orb-1"></div>
      <div class="orb orb-2"></div>
      <div class="orb orb-3"></div>
    </div>
  <div class="auth-brand">
    <div class="logo-ring">🚀</div>
    <h1>AI Onboarding Copilot</h1>
    <p>Sign in to continue your onboarding journey</p>
  </div>
    """, unsafe_allow_html=True)

    tab_login, tab_register = st.tabs(["Login", "Register"])

    with tab_login:
        with st.form("login_form", clear_on_submit=False):
            email = st.text_input("Email", placeholder="you@company.com", key="login_email")
            password = st.text_input("Password", type="password", placeholder="••••••••", key="login_password")
            login_clicked = st.form_submit_button(
                "Sign in",
                use_container_width=True,
                type="primary",
            )

        if login_clicked:
            email = (email or "").strip()
            password = password or ""
            if not email or not password:
                st.error("Please enter your email and password.")
            else:
                with st.spinner("Signing in..."):
                    resp = api(
                        "post",
                        "/auth/login",
                        json={"email": email, "password": password},
                    )
                if resp is not None and resp.status_code == 200:
                    _complete_login(resp.json())
                    st.rerun()
                elif resp is not None:
                    st.error(f"Login failed: {_api_error_detail(resp)}")

    with tab_register:
        with st.form("register_form", clear_on_submit=False):
            r_name = st.text_input("Full Name", placeholder="Jane Doe", key="reg_name")
            r_email = st.text_input("Email", placeholder="you@company.com", key="reg_email")
            r_password = st.text_input("Password", type="password", placeholder="Min. 6 characters", key="reg_password")
            r_experience = st.selectbox(
                "Experience Level",
                ["Junior", "Mid-level", "Senior", "Lead"],
                key="reg_experience",
            )
            r_role = st.selectbox(
                "Account Role",
                ["Employee", "HR", "Admin"],
                key="reg_role",
            )
            register_clicked = st.form_submit_button(
                "Create account",
                use_container_width=True,
                type="primary",
            )

        if register_clicked:
            r_name = (r_name or "").strip()
            r_email = (r_email or "").strip()
            r_password = r_password or ""
            if not r_name or not r_email or not r_password:
                st.error("Please fill in full name, email, and password.")
            elif len(r_password) < 6:
                st.error("Password must be at least 6 characters.")
            else:
                payload = {
                    "name": r_name,
                    "email": r_email,
                    "password": r_password,
                    "experience": r_experience,
                    "role": r_role,
                }
                with st.spinner("Creating your account..."):
                    resp = api("post", "/auth/register", json=payload)
                if resp is not None and resp.status_code == 201:
                    with st.spinner("Signing you in..."):
                        login_resp = api(
                            "post",
                            "/auth/login",
                            json={"email": r_email, "password": r_password},
                        )
                    if login_resp is not None and login_resp.status_code == 200:
                        _complete_login(login_resp.json())
                        st.rerun()
                    else:
                        st.success("Account created! Please sign in on the Login tab.")
                elif resp is not None:
                    st.error(f"Registration failed: {_api_error_detail(resp)}")

    st.markdown(
        '<p class="auth-footer">Enterprise AI onboarding · Secure JWT authentication</p>',
        unsafe_allow_html=True,
    )


def _build_nav_items():
    items = [
        ("🏠 Dashboard", "dashboard"),
        ("💬 HR Assistant", "chatbot"),
        ("🗺️ Onboarding Plan", "onboarding"),
        ("📊 Skill Gap Analysis", "skills"),
        ("📚 Learning Path", "learning"),
        ("🤝 Find a Mentor", "mentors"),
    ]
    if st.session_state.get("user_role") in ("Admin", "HR"):
        items.append(("📁 Document Manager", "documents"))
    if st.session_state.get("user_role") == "Admin":
        items.append(("⚙️ Admin Panel", "admin"))
    return items


def show_sidebar():
    with st.sidebar:
        role_icon = "👑" if st.session_state.get("user_role") == "Admin" else "👤"
        st.markdown(f"""
        <div style="text-align:center; padding: 16px 0;">
          <div style="font-size:3rem;">{role_icon}</div>
          <div style="font-size:1.1rem; font-weight:700; color:#60a5fa;">{st.session_state.user_name}</div>
          <div style="font-size:0.8rem; color:#94a3b8;">{st.session_state.user_role} · {st.session_state.user_dept}</div>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("---")
        st.markdown("**Navigation**")

        nav_items = _build_nav_items()
        labels = [label for label, _ in nav_items]
        keys = [key for _, key in nav_items]

        if st.session_state.page not in keys:
            st.session_state.page = "dashboard"

        selected_label = st.radio(
            "nav_menu",
            labels,
            index=keys.index(st.session_state.page),
            label_visibility="collapsed",
            key="sidebar_nav_radio",
        )
        selected_page = keys[labels.index(selected_label)]
        if selected_page != st.session_state.page:
            st.session_state.page = selected_page
            st.rerun()

        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True, key="btn_logout"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()


from frontend.views import (
    dashboard,
    chatbot,
    onboarding,
    skills,
    learning,
    mentors,
    documents,
    admin,
)

PAGE_MAP = {
    "dashboard": dashboard.show,
    "chatbot": chatbot.show,
    "onboarding": onboarding.show,
    "skills": skills.show,
    "learning": learning.show,
    "mentors": mentors.show,
    "documents": documents.show,
    "admin": admin.show,
}


if not st.session_state.get("token"):
    show_login()
else:
    show_sidebar()
    page_key = st.session_state.get("page", "dashboard")
    page_fn = PAGE_MAP.get(page_key, dashboard.show)
    page_fn(api)
