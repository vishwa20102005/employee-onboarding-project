"""
skill_routes.py
────────────────
Endpoints for skill gap analysis and learning recommendations.
"""

import json
import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import User, SkillGapReport, LearningRecommendation
from backend.auth.security import get_current_user
from skill_gap_engine.skill_gap_engine import analyze_skill_gap
from learning_engine.learning_engine import generate_learning_recommendations

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/skills", tags=["Skill Gap & Learning"])


class SkillGapRequest(BaseModel):
    current_skills: List[str]
    target_role: str
    experience: str = "Mid-level"


class LearningRequest(BaseModel):
    target_role: str
    missing_skills: List[str]
    experience: str = "Mid-level"


@router.post("/analyze-gap")
def analyze_gap(
    payload: SkillGapRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Analyse skill gap between current skills and a target role."""
    if not payload.current_skills:
        raise HTTPException(status_code=400, detail="Please provide at least one current skill.")
    if not payload.target_role.strip():
        raise HTTPException(status_code=400, detail="Target role cannot be empty.")

    report = analyze_skill_gap(payload.current_skills, payload.target_role, payload.experience)

    # Persist
    record = SkillGapReport(
        user_id=current_user.id,
        target_role=payload.target_role,
        report=json.dumps(report),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {"report_id": record.id, "report": report}


@router.get("/my-reports")
def get_my_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get all skill gap reports for the current user."""
    reports = (
        db.query(SkillGapReport)
        .filter(SkillGapReport.user_id == current_user.id)
        .order_by(SkillGapReport.created_at.desc())
        .all()
    )
    return [
        {
            "report_id": r.id,
            "target_role": r.target_role,
            "report": json.loads(r.report),
            "created_at": r.created_at.isoformat(),
        }
        for r in reports
    ]


@router.post("/learning-recommendations")
def get_learning_recommendations(
    payload: LearningRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate personalized learning path based on skill gaps."""
    recommendations = generate_learning_recommendations(
        name=current_user.name,
        department=current_user.department,
        target_role=payload.target_role,
        missing_skills=payload.missing_skills,
        experience=payload.experience,
    )

    # Persist
    record = LearningRecommendation(
        user_id=current_user.id,
        recommendations=json.dumps(recommendations),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {"recommendation_id": record.id, "recommendations": recommendations}
