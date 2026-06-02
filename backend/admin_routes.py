"""
admin_routes.py
────────────────
Admin-only endpoints: employee management, analytics, and system overview.
"""

import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from backend.database.connection import get_db
from backend.database.models import User, Document, Query, Mentor
from backend.auth.security import RoleChecker

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/admin", tags=["Admin Dashboard"])

admin_only = RoleChecker(["Admin"])


# ── Employee Management ───────────────────────────────────────────────────────
@router.get("/employees")
def list_employees(
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only),
):
    """List all registered employees."""
    users = db.query(User).all()
    return [
        {
            "id": u.id,
            "employee_id": u.employee_id,
            "name": u.name,
            "email": u.email,
            "department": u.department,
            "designation": u.designation,
            "role": u.role,
            "created_at": u.created_at.isoformat(),
        }
        for u in users
    ]


@router.delete("/employees/{user_id}")
def delete_employee(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only),
):
    """Delete an employee account (Admin only)."""
    if current_user.id == user_id:
        raise HTTPException(status_code=400, detail="You cannot delete your own account.")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Employee not found.")
    db.delete(user)
    db.commit()
    return {"message": f"Employee '{user.name}' deleted."}


# ── Analytics ─────────────────────────────────────────────────────────────────
@router.get("/analytics/overview")
def analytics_overview(
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only),
):
    """High-level analytics overview for the admin dashboard."""
    total_users = db.query(func.count(User.id)).scalar()
    total_docs = db.query(func.count(Document.id)).scalar()
    total_queries = db.query(func.count(Query.id)).scalar()
    total_mentors = db.query(func.count(Mentor.id)).scalar()
    avg_rating = db.query(func.avg(Query.feedback_rating)).scalar()

    return {
        "total_employees": total_users,
        "total_documents": total_docs,
        "total_chat_queries": total_queries,
        "total_mentors": total_mentors,
        "average_feedback_rating": round(avg_rating, 2) if avg_rating else None,
    }


@router.get("/analytics/popular-queries")
def popular_queries(
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only),
):
    """Return the most recent chat queries across all users."""
    queries = (
        db.query(Query)
        .order_by(Query.timestamp.desc())
        .limit(limit)
        .all()
    )
    return [
        {
            "id": q.id,
            "question": q.question,
            "answer_snippet": q.answer[:120] + "...",
            "user_id": q.user_id,
            "timestamp": q.timestamp.isoformat(),
            "rating": q.feedback_rating,
        }
        for q in queries
    ]


@router.get("/analytics/departments")
def department_breakdown(
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only),
):
    """Employee count by department."""
    results = (
        db.query(User.department, func.count(User.id).label("count"))
        .group_by(User.department)
        .all()
    )
    return [{"department": r[0], "count": r[1]} for r in results]
