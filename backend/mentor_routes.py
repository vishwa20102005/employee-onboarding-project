"""
mentor_routes.py
─────────────────
Endpoints for mentor management and AI-powered mentor matching.
"""

import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import User, Mentor
from backend.auth.security import get_current_user, RoleChecker
from mentor_engine.mentor_engine import match_mentors

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/mentors", tags=["Mentor Matching"])

admin_or_hr = RoleChecker(["Admin", "HR"])


class MentorCreate(BaseModel):
    mentor_name: str
    email: EmailStr
    department: str
    skills: str  # comma-separated
    experience: int  # years
    availability: str = "Available"


class MentorMatchRequest(BaseModel):
    target_role: str
    missing_skills: List[str] = []
    experience: str = "Mid-level"


# ── CRUD ──────────────────────────────────────────────────────────────────────
@router.post("/", status_code=status.HTTP_201_CREATED)
def add_mentor(
    payload: MentorCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_hr),
):
    """Add a new mentor to the database (Admin/HR only)."""
    if db.query(Mentor).filter(Mentor.email == payload.email).first():
        raise HTTPException(status_code=400, detail="A mentor with this email already exists.")

    mentor = Mentor(**payload.model_dump())
    db.add(mentor)
    db.commit()
    db.refresh(mentor)
    return {"message": "Mentor added successfully.", "mentor_id": mentor.id}


@router.get("/", response_model=List[dict])
def list_mentors(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all available mentors."""
    mentors = db.query(Mentor).all()
    return [
        {
            "id": m.id,
            "mentor_name": m.mentor_name,
            "department": m.department,
            "skills": m.skills,
            "experience": m.experience,
            "availability": m.availability,
            "email": m.email,
        }
        for m in mentors
    ]


@router.delete("/{mentor_id}")
def delete_mentor(
    mentor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_or_hr),
):
    """Delete a mentor record (Admin/HR only)."""
    mentor = db.query(Mentor).filter(Mentor.id == mentor_id).first()
    if not mentor:
        raise HTTPException(status_code=404, detail="Mentor not found.")
    db.delete(mentor)
    db.commit()
    return {"message": "Mentor deleted."}


# ── AI Matching ───────────────────────────────────────────────────────────────
@router.post("/match")
def match_mentor(
    payload: MentorMatchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Find top-5 mentor matches based on skills, role, and department."""
    all_mentors = db.query(Mentor).all()
    mentors_data = [
        {
            "id": m.id,
            "mentor_name": m.mentor_name,
            "department": m.department,
            "skills": m.skills,
            "experience": m.experience,
            "availability": m.availability,
            "email": m.email,
        }
        for m in all_mentors
    ]

    user_skills = [s.strip() for s in (current_user.skills or "").split(",") if s.strip()]

    recommendations = match_mentors(
        mentee_name=current_user.name,
        department=current_user.department,
        skills=user_skills,
        target_role=payload.target_role,
        experience=payload.experience,
        missing_skills=payload.missing_skills,
        all_mentors=mentors_data,
    )

    return {"top_mentors": recommendations}
