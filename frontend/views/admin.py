"""admin.py — Admin dashboard: analytics, employee management, mentor management."""

import streamlit as st
import plotly.express as px
from frontend.utils import parse_response


def show(api):
    if st.session_state.get("user_role") != "Admin":
        st.error("🔒 Access denied. Admin role required.")
        return

    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e3a5f, #2e86ab); border-radius:16px; padding:28px; margin-bottom:24px;">
      <h1 style="color:white; margin:0;">⚙️ Admin Panel</h1>
      <p style="color:rgba(255,255,255,0.8); margin:4px 0 0;">System overview, analytics, and management tools.</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📊 Analytics", "👥 Employees", "🤝 Mentors"])

    with tab1:
        ov = parse_response(api("get", "/admin/analytics/overview"))
        if ov:
            cols = st.columns(5)
            metrics = [
                ("👥 Employees", ov.get("total_employees", 0)),
                ("📄 Documents", ov.get("total_documents", 0)),
                ("💬 Total Queries", ov.get("total_chat_queries", 0)),
                ("🤝 Mentors", ov.get("total_mentors", 0)),
                ("⭐ Avg Rating", f"{ov.get('average_feedback_rating') or 'N/A'}"),
            ]
            for col, (label, val) in zip(cols, metrics):
                with col:
                    st.markdown(f"""
                    <div class="metric-card">
                      <div class="metric-value">{val}</div>
                      <div style="font-size:0.85rem;color:#60a5fa;font-weight:600;">{label}</div>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.warning("Could not load analytics overview.")

        st.markdown("<br>", unsafe_allow_html=True)
        col_l, col_r = st.columns(2)

        with col_l:
            depts = parse_response(api("get", "/admin/analytics/departments"), default=[])
            if depts:
                st.markdown("#### 🏢 Employees by Department")
                fig = px.pie(
                    values=[d["count"] for d in depts],
                    names=[d["department"] for d in depts],
                    color_discrete_sequence=px.colors.sequential.Blues_r,
                    hole=0.4,
                )
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    font_color="#94a3b8",
                    margin=dict(l=10, r=10, t=10, b=10),
                    height=300,
                )
                st.plotly_chart(fig, use_container_width=True)

        with col_r:
            queries = parse_response(
                api("get", "/admin/analytics/popular-queries?limit=10"),
                default=[],
            )
            if queries:
                st.markdown("#### 💬 Recent Queries")
                for q in queries[:5]:
                    question = q.get("question", "")[:60]
                    with st.expander(f"❓ {question}..."):
                        st.markdown(f"**Answer:** {q.get('answer_snippet', '')}")
                        st.caption(
                            f"🕒 {q.get('timestamp', '')[:16]} | "
                            f"⭐ Rating: {q.get('rating', 'N/A')}"
                        )

    with tab2:
        employees = parse_response(api("get", "/admin/employees"), default=None)
        if employees is None:
            st.error("Failed to load employees.")
        else:
            st.markdown(f"#### 👥 All Employees ({len(employees)})")
            search = st.text_input(
                "🔍 Search by name or department",
                placeholder="Type to filter...",
                key="emp_search",
            )
            if search:
                employees = [
                    e for e in employees
                    if search.lower() in e.get("name", "").lower()
                    or search.lower() in e.get("department", "").lower()
                ]
            for emp in employees:
                col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                with col1:
                    role_badge = {"Admin": "🔴", "HR": "🟡", "Employee": "🟢"}.get(
                        emp.get("role"), "⚪"
                    )
                    st.markdown(f"**{role_badge} {emp.get('name')}** `{emp.get('employee_id')}`")
                with col2:
                    st.caption(f"🏢 {emp.get('department')} | {emp.get('designation')}")
                with col3:
                    st.caption(f"📧 {emp.get('email')}")
                with col4:
                    if st.button("🗑️", key=f"del_emp_{emp.get('id')}", help="Delete employee"):
                        del_resp = api("delete", f"/admin/employees/{emp['id']}")
                        if del_resp and del_resp.status_code == 200:
                            st.rerun()
                        elif del_resp:
                            st.error(del_resp.json().get("detail", "Delete failed"))
                st.markdown("---")

    with tab3:
        st.markdown("#### ➕ Add New Mentor")
        with st.form("add_mentor_form"):
            c1, c2 = st.columns(2)
            with c1:
                m_name = st.text_input("Mentor Name")
                m_email = st.text_input("Mentor Email")
                m_dept = st.text_input("Department")
            with c2:
                m_skills = st.text_input("Skills (comma-separated)")
                m_exp = st.number_input("Years of Experience", min_value=0, max_value=50, value=5)
                m_avail = st.selectbox("Availability", ["Available", "Busy"])
            add_submitted = st.form_submit_button("➕ Add Mentor", use_container_width=True)

        if add_submitted:
            if not m_name or not m_email:
                st.error("Name and email are required.")
            else:
                resp = api(
                    "post",
                    "/mentors/",
                    json={
                        "mentor_name": m_name,
                        "email": m_email,
                        "department": m_dept,
                        "skills": m_skills,
                        "experience": int(m_exp),
                        "availability": m_avail,
                    },
                )
                if resp and resp.status_code == 201:
                    st.success(f"✅ Mentor '{m_name}' added!")
                    st.rerun()
                elif resp:
                    st.error(f"❌ {resp.json().get('detail', 'Error')}")

        mentors = parse_response(api("get", "/mentors/"), default=[])
        st.markdown(f"#### 🤝 Current Mentors ({len(mentors)})")
        for m in mentors:
            col1, col2, col3 = st.columns([3, 3, 1])
            with col1:
                st.markdown(f"**👤 {m.get('mentor_name')}** — {m.get('department')}")
            with col2:
                st.caption(f"💼 {m.get('experience')} yrs | 🟢 {m.get('availability')}")
            with col3:
                if st.button("🗑️", key=f"del_m_{m.get('id')}"):
                    del_resp = api("delete", f"/mentors/{m['id']}")
                    if del_resp and del_resp.status_code == 200:
                        st.rerun()
                    elif del_resp:
                        st.error(del_resp.json().get("detail", "Delete failed"))
            st.markdown("---")
