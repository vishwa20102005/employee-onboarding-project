"""
onboarding_engine.py
─────────────────────
Generates personalised 30-60-90 day onboarding plans using the LLM.
"""

import json
import logging
from rag.llm_factory import get_llm, ONBOARDING_PLAN_PROMPT

logger = logging.getLogger(__name__)

# ── Mock plan (used when LLM is unavailable) ──────────────────────────────────
def _mock_plan(name: str, role: str, department: str) -> dict:
    return {
        "employee": {"name": name, "role": role, "department": department},
        "day_1_30": {
            "title": "Foundation & Orientation",
            "objectives": [
                "Complete company-wide onboarding sessions",
                "Set up development environment and tooling",
                "Meet team members and key stakeholders",
                "Study HR policies, code of conduct, and security guidelines",
                "Attend department kick-off meeting",
            ],
            "key_meetings": ["HR orientation", "IT setup session", "Team lunch", "1-on-1 with manager"],
            "resources": ["Company Handbook", "Security Policy", "Benefits Guide"],
            "milestone": "Complete environment setup and policy training",
        },
        "day_31_60": {
            "title": "Learning & Integration",
            "objectives": [
                "Complete role-specific technical training modules",
                "Shadow team members on active projects",
                "Start contributing to small tasks independently",
                "Identify skill gaps and begin self-learning",
                "Attend weekly team stand-ups regularly",
            ],
            "key_meetings": ["Sprint planning", "Architecture review", "Mentor session (weekly)"],
            "resources": ["Internal docs portal", "Technical architecture guide", "Azure learning paths"],
            "milestone": "Complete first pull request / deliverable reviewed by team",
        },
        "day_61_90": {
            "title": "Ownership & Contribution",
            "objectives": [
                "Own a feature or module end-to-end",
                "Set 3-month performance goals with manager",
                "Contribute to code reviews and design discussions",
                "Share learnings with team (lunch-and-learn)",
                "Draft personal development plan for next quarter",
            ],
            "key_meetings": ["30-60-90 review with manager", "Performance goal setting", "Skip-level 1-on-1"],
            "resources": ["Performance review template", "Career path framework"],
            "milestone": "Independent delivery of assigned project milestone",
        },
    }


def generate_onboarding_plan(
    name: str,
    role: str,
    department: str,
    experience: str,
    skills: str,
) -> dict:
    """
    Generate a structured 30-60-90 day plan.
    Returns a dict with three phase objects.
    """
    logger.info(f"Generating onboarding plan for {name} ({role}, {department})")

    prompt = ONBOARDING_PLAN_PROMPT.format(
        name=name,
        role=role,
        department=department,
        experience=experience,
        skills=skills,
    )

    llm = get_llm(temperature=0.4)
    try:
        if hasattr(llm, "predict"):
            raw = llm.predict(prompt)
        elif hasattr(llm, "invoke"):
            resp = llm.invoke(prompt)
            raw = resp.content if hasattr(resp, "content") else str(resp)
        else:
            raw = str(llm(prompt))

        # Try to parse JSON from the response
        start = raw.find("{")
        end = raw.rfind("}") + 1
        if start != -1 and end > start:
            plan = json.loads(raw[start:end])
            plan["employee"] = {"name": name, "role": role, "department": department}
            return plan
    except Exception as e:
        logger.warning(f"LLM plan generation failed ({e}), using mock plan.")

    return _mock_plan(name, role, department)
