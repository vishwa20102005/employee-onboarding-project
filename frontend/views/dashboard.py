"""dashboard.py — Employee overview dashboard with metrics and charts."""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

from frontend.utils import parse_response, get_skill_match_score, format_sources, truncate


def show(api):
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e3a5f, #2e86ab); border-radius:16px; padding:28px; margin-bottom:24px;">
      <h1 style="color:white; margin:0;">🏠 Welcome Back!</h1>
      <p style="color:rgba(255,255,255,0.8); margin:4px 0 0;">Here's your onboarding overview.</p>
    </div>
    """, unsafe_allow_html=True)

    docs = parse_response(api("get", "/documents/"), default=[])
    history = parse_response(api("get", "/chat/history?limit=100"), default=[])
    plans = parse_response(api("get", "/onboarding/my-plans"), default=[])
    reports = parse_response(api("get", "/skills/my-reports"), default=[])

    docs_count = len(docs) if isinstance(docs, list) else 0
    queries_count = len(history) if isinstance(history, list) else 0
    plans_count = len(plans) if isinstance(plans, list) else 0
    skill_score = get_skill_match_score(reports if isinstance(reports, list) else [])

    c1, c2, c3, c4 = st.columns(4)
    metrics = [
        (c1, "📄 Documents", docs_count, "Knowledge base files"),
        (c2, "💬 Queries Asked", queries_count, "HR questions asked"),
        (c3, "🗺️ Onboarding Plans", plans_count, "Plans generated"),
        (c4, "📊 Skill Match", f"{skill_score:.0f}%", "Latest gap analysis"),
    ]
    for col, label, value, sub in metrics:
        with col:
            st.markdown(f"""
            <div class="metric-card">
              <div class="metric-value">{value}</div>
              <div style="font-size:0.9rem;color:#60a5fa;font-weight:600;margin:4px 0;">{label}</div>
              <div class="metric-label">{sub}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("#### 💬 Chat Activity")
        if history:
            from collections import Counter
            dates = [h.get("timestamp", "")[:10] for h in history if h.get("timestamp")]
            if dates:
                counts = Counter(dates)
                fig = px.bar(
                    x=list(counts.keys()),
                    y=list(counts.values()),
                    labels={"x": "Date", "y": "Queries"},
                    color_discrete_sequence=["#2e86ab"],
                )
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font_color="#94a3b8",
                    margin=dict(l=10, r=10, t=10, b=10),
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No dated chat history yet.")
        else:
            st.info("No chat history yet. Ask your first question in the HR Assistant!")

    with col_right:
        st.markdown("#### 📊 Skill Match Gauge")
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=skill_score,
            domain={"x": [0, 1], "y": [0, 1]},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#94a3b8"},
                "bar": {"color": "#2e86ab"},
                "steps": [
                    {"range": [0, 40], "color": "rgba(239,68,68,0.3)"},
                    {"range": [40, 70], "color": "rgba(245,158,11,0.3)"},
                    {"range": [70, 100], "color": "rgba(16,185,129,0.3)"},
                ],
                "threshold": {
                    "line": {"color": "#60a5fa", "width": 4},
                    "thickness": 0.75,
                    "value": skill_score,
                },
                "bgcolor": "rgba(0,0,0,0)",
            },
            number={"suffix": "%", "font": {"color": "#60a5fa", "size": 36}},
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#94a3b8",
            margin=dict(l=20, r=20, t=10, b=10),
            height=260,
        )
        st.plotly_chart(fig, use_container_width=True)

    if history:
        st.markdown("#### 🕒 Recent Questions")
        for h in history[:5]:
            question = h.get("question", "Question")
            label = truncate(question, 80)
            with st.expander(f"❓ {label}"):
                st.markdown(f"**Answer:** {h.get('answer', '')}")
                src = format_sources(h.get("sources"))
                if src:
                    st.caption(f"📎 Sources: {src}")
                ts = h.get("timestamp", "")[:16]
                rating = h.get("feedback_rating")
                rating_txt = f"{rating} stars" if rating else "N/A"
                st.caption(f"🕒 {ts} | ⭐ Rating: {rating_txt}")
