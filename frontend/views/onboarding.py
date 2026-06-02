"""onboarding.py — 30-60-90 day onboarding plan generator page."""

import streamlit as st
from analytics.pdf_export import export_onboarding_plan_pdf
from frontend.utils import parse_response


def show(api):
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e3a5f, #2e86ab); border-radius:16px; padding:28px; margin-bottom:24px;">
      <h1 style="color:white; margin:0;">🗺️ 30-60-90 Day Onboarding Plan</h1>
      <p style="color:rgba(255,255,255,0.8); margin:4px 0 0;">Get your personalized roadmap to success.</p>
    </div>
    """, unsafe_allow_html=True)

    col_form, col_result = st.columns([1, 2])

    with col_form:
        st.markdown("#### ✏️ Generate Your Plan")
        with st.form("onboarding_form"):
            name = st.text_input("Full Name", value=st.session_state.get("user_name", ""))
            role = st.text_input("Job Role / Designation", placeholder="e.g., Data Scientist")
            department = st.text_input(
                "Department",
                value=st.session_state.get("user_dept", ""),
                placeholder="e.g., Engineering",
            )
            experience = st.selectbox("Experience Level", ["Junior", "Mid-level", "Senior", "Lead"])
            skills = st.text_area(
                "Current Skills (comma-separated)",
                placeholder="Python, SQL, Azure, Machine Learning",
                height=100,
            )
            submitted = st.form_submit_button("🚀 Generate Plan", use_container_width=True)

        if submitted:
            if not role.strip():
                st.error("Please enter your job role.")
            else:
                with st.spinner("🤖 Crafting your personalized plan..."):
                    resp = api(
                        "post",
                        "/onboarding/generate-plan",
                        json={
                            "name": name,
                            "role": role,
                            "department": department,
                            "experience": experience,
                            "skills": skills,
                        },
                    )
                if resp and resp.status_code == 200:
                    data = resp.json()
                    st.session_state["current_plan"] = data["plan"]
                    st.session_state["plan_name"] = name or st.session_state.get("user_name", "Employee")
                    st.session_state["onboarding_pdf_bytes"] = None
                    st.rerun()
                elif resp:
                    st.error(f"❌ {resp.json().get('detail', 'Error generating plan')}")

        plans = parse_response(api("get", "/onboarding/my-plans"), default=[])
        if plans:
            st.markdown("#### 📋 Previous Plans")
            for p in plans[:3]:
                created = p.get("created_at", "")[:10]
                if st.button(
                    f"📅 Plan from {created}",
                    use_container_width=True,
                    key=f"load_plan_{p.get('plan_id')}",
                ):
                    st.session_state["current_plan"] = p["plan"]
                    st.session_state["onboarding_pdf_bytes"] = None
                    st.rerun()

    with col_result:
        plan = st.session_state.get("current_plan")
        if not plan:
            st.markdown("""
            <div style="text-align:center; padding:60px 20px; color:#94a3b8;">
              <div style="font-size:4rem;">🗺️</div>
              <h3 style="color:#60a5fa;">Generate your plan</h3>
              <p>Fill in the form on the left to get your personalized 30-60-90 day roadmap.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            emp = plan.get("employee", {})
            if emp:
                st.markdown(
                    f"**📛 {emp.get('name')}** | {emp.get('role')} — {emp.get('department')}"
                )

            phases = [
                ("day_1_30", "🟢 First 30 Days — Foundation"),
                ("day_31_60", "🔵 Days 31-60 — Learning"),
                ("day_61_90", "🟣 Days 61-90 — Ownership"),
            ]

            for key, title in phases:
                phase = plan.get(key, {})
                if not phase:
                    continue
                with st.expander(title, expanded=True):
                    st.markdown(f"**Theme:** {phase.get('title', '')}")
                    cols = st.columns(3)
                    with cols[0]:
                        st.markdown("**🎯 Objectives**")
                        for obj in phase.get("objectives", []):
                            st.markdown(f"• {obj}")
                    with cols[1]:
                        st.markdown("**📅 Key Meetings**")
                        for m in phase.get("key_meetings", []):
                            st.markdown(f"• {m}")
                    with cols[2]:
                        st.markdown("**📚 Resources**")
                        for r in phase.get("resources", []):
                            st.markdown(f"• {r}")
                    if phase.get("milestone"):
                        st.markdown(f"""
                        <div style="background:rgba(16,185,129,0.15); border:1px solid rgba(16,185,129,0.3);
                             border-radius:8px; padding:10px; margin-top:10px;">
                          🏆 <strong>Milestone:</strong> {phase['milestone']}
                        </div>
                        """, unsafe_allow_html=True)

            st.markdown("---")
            if st.button("⬇️ Prepare PDF Export", use_container_width=True, key="prep_onboarding_pdf"):
                st.session_state["onboarding_pdf_bytes"] = export_onboarding_plan_pdf(
                    plan,
                    st.session_state.get("plan_name", "Employee"),
                )

            if st.session_state.get("onboarding_pdf_bytes"):
                st.download_button(
                    "📄 Download Onboarding Plan PDF",
                    data=st.session_state["onboarding_pdf_bytes"],
                    file_name="onboarding_plan.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    key="download_onboarding_pdf",
                )
