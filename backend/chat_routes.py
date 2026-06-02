"""
chat_routes.py
───────────────
RAG chatbot endpoints: ask questions, get chat history, submit feedback.
"""

import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import User, Query
from backend.auth.security import get_current_user
from rag.chatbot import chat, clear_session

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["RAG Chatbot"])


class ChatRequest(BaseModel):
    question: str
    session_id: Optional[str] = None


class FeedbackRequest(BaseModel):
    query_id: int
    rating: int  # 1–5


@router.post("/ask")
def ask_question(
    payload: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Ask an HR policy question. Returns answer + source citations."""
    if not payload.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    session_id = payload.session_id or f"user_{current_user.id}"
    result = chat(payload.question, session_id)

    # Persist to DB
    query_record = Query(
        user_id=current_user.id,
        question=payload.question,
        answer=result["answer"],
        sources=", ".join(result.get("sources", [])),
        confidence_score=result.get("confidence_score", 1.0),
    )
    db.add(query_record)
    db.commit()
    db.refresh(query_record)

    return {
        "query_id": query_record.id,
        "question": payload.question,
        "answer": result["answer"],
        "sources": result.get("sources", []),
        "confidence_score": result.get("confidence_score", 1.0),
    }


@router.get("/history")
def get_chat_history(
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve the current user's chat history."""
    queries = (
        db.query(Query)
        .filter(Query.user_id == current_user.id)
        .order_by(Query.timestamp.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": q.id,
            "question": q.question,
            "answer": q.answer,
            "sources": q.sources.split(", ") if q.sources else [],
            "confidence_score": q.confidence_score,
            "feedback_rating": q.feedback_rating,
            "timestamp": q.timestamp.isoformat(),
        }
        for q in queries
    ]


@router.post("/feedback")
def submit_feedback(
    payload: FeedbackRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Submit a 1-5 star feedback rating for a chatbot response."""
    if not (1 <= payload.rating <= 5):
        raise HTTPException(status_code=400, detail="Rating must be between 1 and 5.")

    query = db.query(Query).filter(
        Query.id == payload.query_id,
        Query.user_id == current_user.id,
    ).first()

    if not query:
        raise HTTPException(status_code=404, detail="Query not found.")

    query.feedback_rating = payload.rating
    db.commit()
    return {"message": "Feedback submitted. Thank you!"}


@router.delete("/session/{session_id}")
def clear_chat_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
):
    """Clear in-memory conversation history for a session."""
    clear_session(session_id)
    return {"message": f"Session {session_id} cleared."}
