"""chatbot.py — RAG-powered HR Assistant chat interface."""

import streamlit as st


def _ask_question(api, question: str):
    st.session_state.chat_history.append({"role": "user", "content": question})
    resp = api(
        "post",
        "/chat/ask",
        json={
            "question": question,
            "session_id": f"user_{st.session_state.user_id}",
        },
    )
    if resp and resp.status_code == 200:
        data = resp.json()
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": data["answer"],
            "sources": data.get("sources", []),
            "confidence": data.get("confidence_score", 1.0),
            "query_id": data.get("query_id"),
        })
    elif resp:
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": f"Error: {resp.json().get('detail', 'Unknown error')}",
            "sources": [],
            "confidence": 0.0,
        })


def show(api):
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e3a5f, #2e86ab); border-radius:16px; padding:28px; margin-bottom:24px;">
      <h1 style="color:white; margin:0;">💬 HR Assistant</h1>
      <p style="color:rgba(255,255,255,0.8); margin:4px 0 0;">Ask me anything about company policies, benefits, or procedures.</p>
    </div>
    """, unsafe_allow_html=True)

    col_chat, col_info = st.columns([3, 1])

    with col_info:
        st.markdown("#### 💡 Example Questions")
        examples = [
            "How many sick leaves do we get?",
            "What is the reimbursement process?",
            "What are the working hours?",
            "How can I access Azure resources?",
            "What are the security policies?",
            "How do I request a leave?",
        ]
        for i, q in enumerate(examples):
            if st.button(q, use_container_width=True, key=f"example_q_{i}"):
                with st.spinner("Thinking..."):
                    _ask_question(api, q)
                st.rerun()

        st.markdown("---")
        if st.button("🗑️ Clear Chat", use_container_width=True, key="clear_chat"):
            st.session_state.chat_history = []
            api("delete", f"/chat/session/user_{st.session_state.user_id}")
            st.rerun()

    with col_chat:
        if not st.session_state.chat_history:
            st.markdown("""
            <div style="text-align:center; padding: 60px 20px; color:#94a3b8;">
              <div style="font-size:4rem;">🤖</div>
              <h3 style="color:#60a5fa;">Hello! I'm your HR Assistant.</h3>
              <p>Ask me about company policies, leave rules, benefits, or anything onboarding-related.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            for idx, msg in enumerate(st.session_state.chat_history):
                if msg["role"] == "user":
                    st.markdown(f"""
                    <div style="display:flex; justify-content:flex-end; margin:8px 0;">
                      <div class="chat-user">👤 {msg['content']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    sources_html = ""
                    if msg.get("sources"):
                        sources_html = (
                            f"<div style='margin-top:8px; font-size:0.78rem; color:#60a5fa;'>"
                            f"📎 Sources: {', '.join(msg['sources'])}</div>"
                        )
                    confidence = msg.get("confidence", 1.0)
                    conf_color = (
                        "#10b981" if confidence > 0.7
                        else "#f59e0b" if confidence > 0.4
                        else "#ef4444"
                    )
                    st.markdown(f"""
                    <div style="display:flex; justify-content:flex-start; margin:8px 0;">
                      <div class="chat-bot">
                        🤖 {msg['content']}
                        {sources_html}
                        <div style='margin-top:6px; font-size:0.75rem; color:{conf_color};'>
                          Confidence: {int(confidence * 100)}%
                        </div>
                      </div>
                    </div>
                    """, unsafe_allow_html=True)

                    qid = msg.get("query_id")
                    if qid:
                        st.caption("Rate this answer:")
                        cols = st.columns(5)
                        for i in range(5):
                            with cols[i]:
                                if st.button(
                                    "⭐" * (i + 1),
                                    key=f"fb_{idx}_{qid}_{i}",
                                    help=f"{i + 1} star(s)",
                                ):
                                    api(
                                        "post",
                                        "/chat/feedback",
                                        json={"query_id": qid, "rating": i + 1},
                                    )
                                    st.toast(f"Thanks for rating {i + 1} star(s)!")

        st.markdown("<br>", unsafe_allow_html=True)
        with st.form("chat_form", clear_on_submit=True):
            user_input = st.text_input(
                "Ask a question...",
                placeholder="e.g., How many annual leaves do we get?",
                label_visibility="collapsed",
            )
            submitted = st.form_submit_button("Send →", use_container_width=True)

        if submitted and user_input and user_input.strip():
            with st.spinner("🤖 Searching knowledge base..."):
                _ask_question(api, user_input.strip())
            st.rerun()
