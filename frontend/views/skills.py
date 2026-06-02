"""skills.py — Skill gap analysis page with interactive Plotly charts."""

import streamlit as st
import plotly.graph_objects as go
from analytics.pdf_export import export_skill_gap_pdf

ROLE_OPTIONS = [
    "Machine Learning Engineer", "Data Scientist", "Software Engineer",
    "Data Engineer", "DevOps Engineer", "Cloud Architect",
    "AI Engineer", "Full Stack Developer",
]


def show(api):
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e3a5f, #2e86ab); border-radius:16px; padding:28px; margin-bottom:24px;">
      <h1 style="color:white; margin:0;">📊 Skill Gap Analysis</h1>
      <p style="color:rgba(255,255,255,0.8); margin:4px 0 0;">Understand where you are and what you need to get where you want to be.</p>
    </div>
    """, unsafe_allow_html=True)

    col_form, col_result = st.columns([1, 2])

    with col_form:
        st.markdown("#### 🔍 Analyse Your Skills")
        with st.form("skill_gap_form"):
            skills_input = st.text_area(
                "Your Current Skills (one per line or comma-separated)",
                placeholder="Python\nSQL\nAzure\nDocker",
                height=150,
            )
            target_role = st.selectbox("Target Role", ROLE_OPTIONS)
            experience = st.selectbox("Experience Level", ["Junior", "Mid-level", "Senior", "Lead"])
            submitted = st.form_submit_button("🔍 Analyse Gap", use_container_width=True)

        if submitted:
            if not skills_input.strip():
                st.error("Please enter at least one skill.")
            else:
                raw = skills_input.replace("\n", ",").split(",")
                skills_list = [s.strip() for s in raw if s.strip()]
                with st.spinner("🤖 Analysing your skill profile..."):
                    resp = api(
                        "post",
                        "/skills/analyze-gap",
                        json={
                            "current_skills": skills_list,
                            "target_role": target_role,
                            "experience": experience,
                        },
                    )
                if resp and resp.status_code == 200:
                    st.session_state["current_gap_report"] = resp.json()["report"]
                    st.session_state["gap_name"] = st.session_state.get("user_name", "Employee")
                    st.session_state["missing_skills_for_learning"] = resp.json()["report"].get(
                        "missing_critical", []
                    )
                    st.session_state["target_role_for_learning"] = target_role
                    st.session_state["skill_pdf_bytes"] = None
                    st.rerun()
                elif resp:
                    st.error(f"❌ {resp.json().get('detail', 'Error')}")

    with col_result:
        report = st.session_state.get("current_gap_report")
        if not report:
            st.markdown("""
            <div style="text-align:center; padding:60px 20px; color:#94a3b8;">
              <div style="font-size:4rem;">📊</div>
              <h3 style="color:#60a5fa;">Ready to analyse</h3>
              <p>Enter your skills and target role to see your personalised gap analysis.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            score = float(report.get("skill_match_percentage", 0) or 0)

            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=score,
                delta={"reference": 70},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#2e86ab"},
                    "steps": [
                        {"range": [0, 40], "color": "rgba(239,68,68,0.2)"},
                        {"range": [40, 70], "color": "rgba(245,158,11,0.2)"},
                        {"range": [70, 100], "color": "rgba(16,185,129,0.2)"},
                    ],
                    "bgcolor": "rgba(0,0,0,0)",
                },
                number={"suffix": "%", "font": {"color": "#60a5fa", "size": 48}},
                title={"text": f"Skill Match: {report.get('target_role', '')}"},
            ))
            fig_gauge.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#94a3b8",
                margin=dict(l=20, r=20, t=40, b=10),
                height=280,
            )
            st.plotly_chart(fig_gauge, use_container_width=True)

            col1, col2 = st.columns(2)
            with col1:
                matched = report.get("matched_skills", [])
                st.markdown(f"#### ✅ Matched Skills ({len(matched)})")
                for s in matched:
                    st.markdown(f"✅ {s}")
            with col2:
                missing = report.get("missing_critical", [])
                st.markdown(f"#### ❌ Missing Skills ({len(missing)})")
                for s in missing:
                    st.markdown(f"❌ {s}")

            all_skills = (report.get("matched_skills", [])[:6] +
                          report.get("missing_critical", [])[:6])
            if all_skills:
                categories = all_skills
                values_have = [
                    100 if s in report.get("matched_skills", []) else 0
                    for s in categories
                ]
                values_need = [100] * len(categories)
                fig_radar = go.Figure()
                fig_radar.add_trace(go.Scatterpolar(
                    r=values_need, theta=categories, fill="toself",
                    name="Required", line_color="#ef4444", opacity=0.3,
                ))
                fig_radar.add_trace(go.Scatterpolar(
                    r=values_have, theta=categories, fill="toself",
                    name="Current", line_color="#10b981", opacity=0.5,
                ))
                fig_radar.update_layout(
                    polar=dict(bgcolor="rgba(0,0,0,0)", radialaxis=dict(visible=True, range=[0, 100])),
                    paper_bgcolor="rgba(0,0,0,0)",
                    font_color="#94a3b8",
                    showlegend=True,
                    margin=dict(l=20, r=20, t=30, b=10),
                    height=320,
                )
                st.plotly_chart(fig_radar, use_container_width=True)

            st.markdown("---")
            if st.button("⬇️ Prepare Skill Gap PDF", use_container_width=True, key="prep_skill_pdf"):
                st.session_state["skill_pdf_bytes"] = export_skill_gap_pdf(
                    report,
                    st.session_state.get("gap_name", "Employee"),
                )

            if st.session_state.get("skill_pdf_bytes"):
                st.download_button(
                    "📄 Download Skill Gap Report PDF",
                    data=st.session_state["skill_pdf_bytes"],
                    file_name="skill_gap_report.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    key="download_skill_pdf",
                )

            st.markdown("---")
            if st.button(
                "📚 Go to Learning Recommendations →",
                use_container_width=True,
                type="primary",
                key="goto_learning",
            ):
                st.session_state["page"] = "learning"
                st.rerun()
