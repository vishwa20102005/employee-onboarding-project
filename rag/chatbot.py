"""
chatbot.py
──────────
RAG-powered HR Chatbot using LangChain + FAISS.
Supports conversation memory and source citations.
"""

import logging
from typing import List, Tuple, Optional

from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferWindowMemory
from langchain.prompts import PromptTemplate
from langchain_community.vectorstores import FAISS

from backend.config import settings
from rag.llm_factory import get_llm, get_embeddings
from rag.document_processor import similarity_search, VECTOR_DB_PATH, FAISS_INDEX_NAME
import os

logger = logging.getLogger(__name__)

# Per-session memory store (in-memory; replace with Redis for production)
_session_memories: dict = {}


def _get_memory(session_id: str) -> ConversationBufferWindowMemory:
    if session_id not in _session_memories:
        _session_memories[session_id] = ConversationBufferWindowMemory(
            memory_key="chat_history",
            return_messages=True,
            k=10,  # keep last 10 exchanges
            output_key="answer",
        )
    return _session_memories[session_id]


def clear_session(session_id: str) -> None:
    """Clear conversation memory for a given session."""
    _session_memories.pop(session_id, None)


CONDENSE_QUESTION_PROMPT = PromptTemplate.from_template(
    """Given the following conversation and a follow-up question, rephrase the follow-up question
to be a standalone question that captures all relevant context from the chat history.

Chat History:
{chat_history}

Follow-Up Question: {question}

Standalone Question:"""
)

QA_PROMPT = PromptTemplate.from_template(
    """You are an expert HR Onboarding Assistant. Answer the employee's question based on the
provided context from official company documents.

Rules:
- Only use information from the context below.
- If the answer is not in the context, say: "I don't have enough information in our knowledge
  base to answer that. Please contact HR at hr@company.com."
- Be professional, helpful, and concise.
- Always mention the source document when available.

Context:
{context}

Question: {question}

Answer:"""
)


def chat(question: str, session_id: str) -> dict:
    """
    Process a user question through the RAG pipeline.
    Returns answer, source documents, and a confidence proxy score.
    """
    logger.info(f"[Session {session_id}] Question: {question}")

    # ── Retrieve context ─────────────────────────────────────────────────────
    relevant_docs = similarity_search(question, k=5)

    if not relevant_docs:
        # No knowledge base yet — give a graceful fallback
        return {
            "answer": (
                "Our knowledge base is currently empty. "
                "Please ask your HR administrator to upload company policy documents first. "
                "In the meantime, feel free to contact HR at hr@company.com."
            ),
            "sources": [],
            "confidence_score": 0.0,
        }

    # ── Build context string ──────────────────────────────────────────────────
    context_parts = []
    sources = []
    for doc in relevant_docs:
        src = doc.metadata.get("source", "Company Document")
        context_parts.append(f"[Source: {src}]\n{doc.page_content}")
        if src not in sources:
            sources.append(src)
    context = "\n\n---\n\n".join(context_parts)

    # ── Build prompt + call LLM ───────────────────────────────────────────────
    llm = get_llm(temperature=0.2)
    memory = _get_memory(session_id)

    # Get history as plain text
    chat_history = ""
    if memory.chat_memory.messages:
        history_pairs = []
        msgs = memory.chat_memory.messages
        for i in range(0, len(msgs) - 1, 2):
            if i + 1 < len(msgs):
                history_pairs.append(f"Human: {msgs[i].content}\nAssistant: {msgs[i+1].content}")
        chat_history = "\n".join(history_pairs)

    prompt_text = QA_PROMPT.format(context=context, question=question)

    try:
        if hasattr(llm, "predict"):
            answer = llm.predict(prompt_text)
        elif hasattr(llm, "invoke"):
            response = llm.invoke(prompt_text)
            answer = response.content if hasattr(response, "content") else str(response)
        else:
            answer = str(llm(prompt_text))
    except Exception as e:
        logger.error(f"LLM call failed: {e}")
        answer = (
            "I encountered an error processing your question. "
            "Please try again or contact IT support."
        )

    # Save to memory
    memory.save_context({"input": question}, {"answer": answer})

    # Confidence proxy: fraction of retrieved docs that have content
    confidence = min(1.0, len(relevant_docs) / 5.0)

    return {
        "answer": answer,
        "sources": sources,
        "confidence_score": round(confidence, 2),
    }
