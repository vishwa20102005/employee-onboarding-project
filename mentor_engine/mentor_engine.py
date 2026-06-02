"""
mentor_engine.py
─────────────────
AI-powered mentor matching engine.
Scores mentors based on skill overlap, department fit, and experience gap.
Uses LLM for nuanced ranking (with deterministic fallback).
"""

import json
import logging
from typing import List, Dict
from rag.llm_factory import get_llm, MENTOR_MATCHING_PROMPT

logger = logging.getLogger(__name__)


def _skill_overlap_score(mentor_skills: List[str], mentee_missing: List[str]) -> float:
    """Fraction of mentee's missing skills that the mentor possesses."""
    if not mentee_missing:
        return 0.0
    mentor_norm = {s.lower().strip() for s in mentor_skills}
    covered = sum(1 for s in mentee_missing if s.lower().strip() in mentor_norm)
    return round(covered / len(mentee_missing) * 100, 1)


def _deterministic_match(
    mentors: List[Dict],
    mentee_skills: List[str],
    mentee_missing: List[str],
    department: str,
    experience_level: str,
) -> List[Dict]:
    """
    Score and rank mentors using deterministic rules when LLM is unavailable.
    Score breakdown:
      - Skill coverage of missing skills: up to 60 pts
      - Same department: 20 pts
      - Experience bonus (>5 yrs): up to 20 pts
    """
    experience_years = {"Junior": 0, "Mid-level": 3, "Senior": 7, "Lead": 10}.get(experience_level, 2)

    scored = []
    for m in mentors:
        mentor_skills = [s.strip() for s in m.get("skills", "").split(",")]
        skill_score = _skill_overlap_score(mentor_skills, mentee_missing)

        dept_score = 20 if m.get("department", "").lower() == department.lower() else 5

        mentor_exp = int(m.get("experience", 0))
        exp_gap = max(0, mentor_exp - experience_years)
        exp_score = min(20, exp_gap * 3)

        total = round(min(100, skill_score * 0.6 + dept_score + exp_score), 1)

        scored.append({
            "rank": 0,
            "mentor_id": m.get("id"),
            "mentor_name": m.get("mentor_name"),
            "department": m.get("department"),
            "skills": m.get("skills"),
            "experience_years": mentor_exp,
            "availability": m.get("availability", "Unknown"),
            "email": m.get("email", ""),
            "matching_score": total,
            "skill_overlap": skill_score,
            "reasons": [
                f"Covers {skill_score:.0f}% of your target skills",
                f"{'Same' if dept_score == 20 else 'Adjacent'} department",
                f"{mentor_exp} years of experience ({exp_gap} more than you)",
            ],
            "focus_areas": mentor_skills[:4],
        })

    scored.sort(key=lambda x: x["matching_score"], reverse=True)
    for i, m in enumerate(scored[:5], start=1):
        m["rank"] = i

    return scored[:5]


def match_mentors(
    mentee_name: str,
    department: str,
    skills: List[str],
    target_role: str,
    experience: str,
    missing_skills: List[str],
    all_mentors: List[Dict],
) -> List[Dict]:
    """
    Return top-5 mentor recommendations.
    Tries LLM first, falls back to deterministic scoring.
    """
    logger.info(f"Matching mentors for {mentee_name} → {target_role}")

    if not all_mentors:
        return []

    # Prepare mentor summary for the LLM prompt
    mentors_text = "\n".join([
        f"- {m.get('mentor_name')} | Dept: {m.get('department')} | "
        f"Skills: {m.get('skills')} | Experience: {m.get('experience')} yrs | "
        f"Availability: {m.get('availability')}"
        for m in all_mentors
    ])

    prompt = MENTOR_MATCHING_PROMPT.format(
        mentee_name=mentee_name,
        department=department,
        skills=", ".join(skills),
        target_role=target_role,
        experience=experience,
        mentors_list=mentors_text,
    )

    llm = get_llm(temperature=0.3)
    try:
        if hasattr(llm, "predict"):
            raw = llm.predict(prompt)
        elif hasattr(llm, "invoke"):
            resp = llm.invoke(prompt)
            raw = resp.content if hasattr(resp, "content") else str(resp)
        else:
            raw = str(llm(prompt))

        start = raw.find("[")
        end = raw.rfind("]") + 1
        if start != -1 and end > start:
            result = json.loads(raw[start:end])
            return result[:5]
    except Exception as e:
        logger.warning(f"LLM mentor matching failed ({e}), using deterministic scoring.")

    return _deterministic_match(all_mentors, skills, missing_skills, department, experience)
