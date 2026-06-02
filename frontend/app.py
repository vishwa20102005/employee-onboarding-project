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


def show_login():
    st.markdown("""
    <div class="hero">
      <h1>🚀 AI Onboarding Copilot</h1>
      <p>Your intelligent guide to a successful career start</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        tab1, tab2 = st.tabs(["🔐 Login", "✏️ Register"])

        with tab1:
            with st.form("login_form", clear_on_submit=False):
                email = st.text_input("Email", placeholder="you@company.com")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Login →", use_container_width=True)
                if submitted:
                    if not email or not password:
                        st.error("Please enter email and password.")
                    else:
                        resp = api("post", "/auth/login", json={"email": email, "password": password})
                        if resp and resp.status_code == 200:
                            data = resp.json()
                            st.session_state.token = data["access_token"]
                            st.session_state.user_id = data["user_id"]
                            st.session_state.user_name = data["name"]
                            st.session_state.user_role = data["role"]
                            st.session_state.user_dept = data["department"]
                            st.session_state.page = "dashboard"
                            st.session_state.chat_history = []
                            st.rerun()
                        elif resp:
                            detail = resp.json().get("detail", "Login failed")
                            st.error(f"❌ {detail}")

        with tab2:
            with st.form("register_form", clear_on_submit=False):
                c1, c2 = st.columns(2)
                with c1:
                    r_name = st.text_input("Full Name")
                    r_email = st.text_input("Email")
                    r_emp_id = st.text_input("Employee ID")
                    r_dept = st.text_input("Department")
                with c2:
                    r_designation = st.text_input("Designation / Role")
                    r_experience = st.selectbox(
                        "Experience Level",
                        ["Junior", "Mid-level", "Senior", "Lead"],
                    )
                    r_skills = st.text_input(
                        "Skills (comma-separated)",
                        placeholder="Python, SQL, Azure",
                    )
                    r_role = st.selectbox("Account Role", ["Employee", "HR", "Admin"])
                r_password = st.text_input("Password", type="password")
                r_submitted = st.form_submit_button("Register →", use_container_width=True)
                if r_submitted:
                    payload = {
                        "name": r_name,
                        "email": r_email,
                        "employee_id": r_emp_id,
                        "department": r_dept,
                        "designation": r_designation,
                        "experience": r_experience,
                        "skills": r_skills,
                        "role": r_role,
                        "password": r_password,
                    }
                    resp = api("post", "/auth/register", json=payload)
                    if resp and resp.status_code == 201:
                        st.success("✅ Registration successful! Please login.")
                    elif resp:
                        st.error(f"❌ {resp.json().get('detail', 'Registration failed')}")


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
