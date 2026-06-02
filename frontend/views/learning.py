"""learning.py — AI-powered learning path recommendation page."""

import streamlit as st

ROLE_OPTIONS = [
    "Machine Learning Engineer", "Data Scientist", "Software Engineer",
    "Data Engineer", "DevOps Engineer", "Cloud Architect",
    "AI Engineer", "Full Stack Developer",
]

PRIORITY_COLOR = {"High": "#ef4444", "Medium": "#f59e0b", "Low": "#10b981"}


def show(api):
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e3a5f, #2e86ab); border-radius:16px; padding:28px; margin-bottom:24px;">
      <h1 style="color:white; margin:0;">📚 Learning Path</h1>
      <p style="color:rgba(255,255,255,0.8); margin:4px 0 0;">Your personalized AI-curated learning journey.</p>
    </div>
    """, unsafe_allow_html=True)

    col_form, col_result = st.columns([1, 2])

    with col_form:
        st.markdown("#### ✏️ Configure Learning Path")
        default_role = st.session_state.get("target_role_for_learning", "")
        role_index = (
            ROLE_OPTIONS.index(default_role)
            if default_role in ROLE_OPTIONS
            else 0
        )
        with st.form("learning_form"):
            target_role = st.selectbox("Target Role", ROLE_OPTIONS, index=role_index)
            default_missing = ", ".join(st.session_state.get("missing_skills_for_learning", []))
            missing_input = st.text_area(
                "Missing Skills (comma-separated)",
                value=default_missing,
                placeholder="TensorFlow, MLOps, NLP",
                height=120,
            )
            experience = st.selectbox("Experience Level", ["Junior", "Mid-level", "Senior", "Lead"])
            submitted = st.form_submit_button("📚 Generate Learning Path", use_container_width=True)

        if submitted:
            missing_list = [s.strip() for s in missing_input.split(",") if s.strip()]
            with st.spinner("🤖 Building your personalised learning path..."):
                resp = api(
                    "post",
                    "/skills/learning-recommendations",
                    json={
                        "target_role": target_role,
                        "missing_skills": missing_list,
                        "experience": experience,
                    },
                )
            if resp and resp.status_code == 200:
                st.session_state["current_learning"] = resp.json()["recommendations"]
                st.session_state["target_role_for_learning"] = target_role
                st.rerun()
            elif resp:
                st.error(f"❌ {resp.json().get('detail', 'Error')}")

    with col_result:
        recs = st.session_state.get("current_learning")
        if not recs:
            st.markdown("""
            <div style="text-align:center; padding:60px 20px; color:#94a3b8;">
              <div style="font-size:4rem;">📚</div>
              <h3 style="color:#60a5fa;">Ready to learn</h3>
              <p>Configure your target role and missing skills to get a curated learning path.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            courses = recs.get("courses", {})
            level_config = [
                ("beginner", "🟢 Beginner Courses", "#10b981"),
                ("intermediate", "🔵 Intermediate Courses", "#2e86ab"),
                ("advanced", "🟣 Advanced Courses", "#7c3aed"),
            ]

            for level_key, level_title, color in level_config:
                level_courses = courses.get(level_key, [])
                if not level_courses:
                    continue
                st.markdown(f"#### {level_title}")
                for course in level_courses:
                    priority = course.get("priority", "Medium")
                    p_color = PRIORITY_COLOR.get(priority, "#94a3b8")
                    st.markdown(f"""
                    <div class="card" style="border-left: 3px solid {color};">
                      <div style="display:flex; justify-content:space-between; align-items:center;">
                        <div>
                          <div style="font-weight:600; color:#e2e8f0; font-size:1rem;">
                            📖 {course.get('title', 'Course')}
                          </div>
                          <div style="color:#94a3b8; font-size:0.85rem; margin-top:4px;">
                            🌐 {course.get('platform', '')} &nbsp;|&nbsp; ⏱️ {course.get('duration', '')}
                            &nbsp;|&nbsp; 🎯 Skill: {course.get('skill', '')}
                          </div>
                        </div>
                        <div style="background:{p_color}22; border:1px solid {p_color};
                             border-radius:6px; padding:4px 10px; color:{p_color}; font-size:0.8rem; font-weight:600;">
                          {priority}
                        </div>
                      </div>
                    </div>
                    """, unsafe_allow_html=True)

            certs = recs.get("certifications", [])
            if certs:
                st.markdown("#### 🏆 Recommended Certifications")
                for i, cert in enumerate(certs, 1):
                    st.markdown(f"🏅 **#{i}** {cert}")
