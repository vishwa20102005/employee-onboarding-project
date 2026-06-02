"""
onboarding_routes.py
─────────────────────
Endpoints for generating and fetching 30-60-90 day onboarding plans.
"""

import json
import logging
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import User, OnboardingPlan
from backend.auth.security import get_current_user
from onboarding_engine.onboarding_engine import generate_onboarding_plan

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/onboarding", tags=["Onboarding Plan"])


class OnboardingRequest(BaseModel):
    name: str | None = None
    role: str | None = None
    department: str | None = None
    experience: str = "Mid-level"
    skills: str = ""


@router.post("/generate-plan")
def generate_plan(
    payload: OnboardingRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate a personalized 30-60-90 day onboarding plan."""
    name = payload.name or current_user.name
    role = payload.role or current_user.designation
    department = payload.department or current_user.department
    experience = payload.experience or current_user.experience or "Mid-level"
    skills = payload.skills or current_user.skills or ""

    plan = generate_onboarding_plan(name, role, department, experience, skills)

    # Persist
    record = OnboardingPlan(
        user_id=current_user.id,
        generated_plan=json.dumps(plan),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {"plan_id": record.id, "plan": plan}


@router.get("/my-plans")
def get_my_plans(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve all onboarding plans generated for the current user."""
    plans = (
        db.query(OnboardingPlan)
        .filter(OnboardingPlan.user_id == current_user.id)
        .order_by(OnboardingPlan.created_at.desc())
        .all()
    )
    return [
        {
            "plan_id": p.id,
            "plan": json.loads(p.generated_plan),
            "created_at": p.created_at.isoformat(),
        }
        for p in plans
    ]
