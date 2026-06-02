"""documents.py — Document upload and management page (Admin/HR)."""

import streamlit as st
from frontend.utils import parse_response


def show(api):
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e3a5f, #2e86ab); border-radius:16px; padding:28px; margin-bottom:24px;">
      <h1 style="color:white; margin:0;">📁 Document Manager</h1>
      <p style="color:rgba(255,255,255,0.8); margin:4px 0 0;">Upload HR policies and company documents to power the AI assistant.</p>
    </div>
    """, unsafe_allow_html=True)

    col_upload, col_list = st.columns([1, 2])

    with col_upload:
        st.markdown("#### ⬆️ Upload Document")
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type=["pdf"],
            help="Upload HR policies, handbooks, training materials, etc.",
            key="doc_uploader",
        )
        if uploaded_file is not None:
            st.markdown(f"**Selected:** `{uploaded_file.name}` ({uploaded_file.size / 1024:.1f} KB)")
            if st.button("📤 Upload & Index", use_container_width=True, type="primary", key="upload_doc_btn"):
                with st.spinner(f"Uploading and indexing `{uploaded_file.name}`..."):
                    resp = api(
                        "post",
                        "/documents/upload",
                        files={
                            "file": (
                                uploaded_file.name,
                                uploaded_file.getvalue(),
                                "application/pdf",
                            )
                        },
                    )
                if resp and resp.status_code == 201:
                    data = resp.json()
                    st.success(f"✅ Uploaded! {data.get('chunks_indexed', 0)} chunks indexed.")
                    st.rerun()
                elif resp:
                    st.error(f"❌ {resp.json().get('detail', 'Upload failed')}")

        st.markdown("---")
        st.markdown("""
        #### 📋 Supported Document Types
        - HR Policies, Leave & Benefits
        - Company Handbook, Security Policies
        - Training & Technical Documentation
        """)

    with col_list:
        st.markdown("#### 📚 Knowledge Base Documents")
        docs = parse_response(api("get", "/documents/"), default=None)
        if docs is None:
            st.error("Failed to load documents.")
        elif not docs:
            st.info("📭 No documents uploaded yet. Upload your first document to power the HR Assistant!")
        else:
            st.markdown(f"**Total:** {len(docs)} document(s) indexed")
            for doc in docs:
                col_name, col_date, col_del = st.columns([3, 2, 1])
                with col_name:
                    st.markdown(f"📄 **{doc.get('file_name', 'Document')}**")
                with col_date:
                    st.caption(f"🕒 {doc.get('upload_date', '')[:10]}")
                    if doc.get("uploaded_by"):
                        st.caption(f"👤 {doc['uploaded_by']}")
                with col_del:
                    if st.button("🗑️", key=f"del_doc_{doc.get('id')}", help="Delete document"):
                        del_resp = api("delete", f"/documents/{doc['id']}")
                        if del_resp and del_resp.status_code == 200:
                            st.rerun()
                        elif del_resp:
                            st.error(del_resp.json().get("detail", "Delete failed"))
                st.markdown("---")
