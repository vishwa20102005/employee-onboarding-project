"""mentors.py — AI mentor matching page."""

import streamlit as st
from frontend.utils import parse_response

ROLE_OPTIONS = [
    "Machine Learning Engineer", "Data Scientist", "Software Engineer",
    "Data Engineer", "DevOps Engineer", "Cloud Architect",
    "AI Engineer", "Full Stack Developer",
]


def show(api):
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e3a5f, #2e86ab); border-radius:16px; padding:28px; margin-bottom:24px;">
      <h1 style="color:white; margin:0;">🤝 Find Your Mentor</h1>
      <p style="color:rgba(255,255,255,0.8); margin:4px 0 0;">AI-powered mentor matching based on your skills and goals.</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["🔍 Find Mentors", "👥 Browse All Mentors"])

    with tab1:
        col_form, col_result = st.columns([1, 2])

        with col_form:
            st.markdown("#### 🎯 Match Criteria")
            with st.form("mentor_match_form"):
                target_role = st.selectbox("Target Role", ROLE_OPTIONS)
                missing_input = st.text_area(
                    "Skills You Want to Learn (comma-separated)",
                    placeholder="TensorFlow, MLOps, NLP, Azure ML",
                    height=100,
                )
                experience = st.selectbox("Your Experience Level", ["Junior", "Mid-level", "Senior", "Lead"])
                submitted = st.form_submit_button("🤖 Find My Mentors", use_container_width=True)

            if submitted:
                missing_list = [s.strip() for s in missing_input.split(",") if s.strip()]
                with st.spinner("🤖 Finding your ideal mentors..."):
                    resp = api(
                        "post",
                        "/mentors/match",
                        json={
                            "target_role": target_role,
                            "missing_skills": missing_list,
                            "experience": experience,
                        },
                    )
                if resp and resp.status_code == 200:
                    st.session_state["mentor_matches"] = resp.json()["top_mentors"]
                    st.rerun()
                elif resp:
                    st.error(f"❌ {resp.json().get('detail', 'Error')}")

        with col_result:
            matches = st.session_state.get("mentor_matches")
            if not matches:
                st.markdown("""
                <div style="text-align:center; padding:60px 20px; color:#94a3b8;">
                  <div style="font-size:4rem;">🤝</div>
                  <h3 style="color:#60a5fa;">Find your ideal mentor</h3>
                  <p>Fill in the form to get AI-powered mentor recommendations.</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                for m in matches:
                    score = float(m.get("matching_score", 0) or 0)
                    bar_color = "#10b981" if score >= 70 else "#f59e0b" if score >= 40 else "#ef4444"
                    rank = m.get("rank", "")
                    reasons = m.get("reasons", [])
                    focus = m.get("focus_areas", [])
                    focus_str = ", ".join(focus[:4]) if isinstance(focus, list) else str(focus)
                    medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else "🎖️"

                    st.markdown(f"""
                    <div class="card">
                      <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                        <div>
                          <div style="font-size:1.3rem; font-weight:700; color:#e2e8f0;">
                            {medal} {m.get('mentor_name', 'Mentor')}
                          </div>
                          <div style="color:#94a3b8; font-size:0.85rem; margin-top:4px;">
                            🏢 {m.get('department', '')} &nbsp;|&nbsp;
                            💼 {m.get('experience_years', m.get('experience', ''))} yrs exp &nbsp;|&nbsp;
                            🟢 {m.get('availability', 'Unknown')}
                          </div>
                          <div style="margin-top:8px; color:#94a3b8; font-size:0.82rem;">
                            🎯 <strong>Focus:</strong> {focus_str}
                          </div>
                        </div>
                        <div style="text-align:center; min-width:80px;">
                          <div style="font-size:2rem; font-weight:700; color:{bar_color};">{score:.0f}%</div>
                          <div style="font-size:0.75rem; color:#94a3b8;">Match</div>
                        </div>
                      </div>
                    </div>
                    """, unsafe_allow_html=True)
                    for r in reasons:
                        st.caption(f"• {r}")
                    if m.get("email"):
                        st.caption(f"📧 {m['email']}")

    with tab2:
        st.markdown("#### 👥 All Available Mentors")
        mentors = parse_response(api("get", "/mentors/"), default=None)
        if mentors is None:
            st.error("Failed to load mentors.")
        elif not mentors:
            st.info("No mentors have been added yet. Ask your HR administrator to add mentors.")
        else:
            cols = st.columns(3)
            for i, m in enumerate(mentors):
                with cols[i % 3]:
                    avail_color = "#10b981" if m.get("availability") == "Available" else "#f59e0b"
                    skills_txt = m.get("skills", "")
                    st.markdown(f"""
                    <div class="card">
                      <div style="font-weight:700; color:#e2e8f0; font-size:1rem;">👤 {m.get('mentor_name', '')}</div>
                      <div style="color:#94a3b8; font-size:0.82rem; margin-top:6px;">
                        🏢 {m.get('department', '')}<br>
                        💼 {m.get('experience', '')} years exp<br>
                        <span style="color:{avail_color};">⬤</span> {m.get('availability', '')}
                      </div>
                      <div style="margin-top:8px; font-size:0.8rem; color:#60a5fa;">
                        🛠️ {skills_txt[:60]}{'...' if len(skills_txt) > 60 else ''}
                      </div>
                    </div>
                    """, unsafe_allow_html=True)
