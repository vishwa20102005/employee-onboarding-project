"""
learning_engine.py
───────────────────
Generates personalised learning paths and certification recommendations
based on skill gaps identified for an employee.
"""

import json
import logging
from typing import List
from rag.llm_factory import get_llm, LEARNING_RECOMMENDATION_PROMPT

logger = logging.getLogger(__name__)

# ── Static learning resource catalogue (fallback) ─────────────────────────────
LEARNING_CATALOGUE = {
    "Python": {
        "beginner": {"title": "Python for Everybody", "platform": "Coursera", "duration": "40 hrs", "priority": "High"},
        "intermediate": {"title": "Python 3 Bootcamp", "platform": "Udemy", "duration": "30 hrs", "priority": "High"},
        "advanced": {"title": "Advanced Python Programming", "platform": "Pluralsight", "duration": "20 hrs", "priority": "Medium"},
    },
    "Machine Learning": {
        "beginner": {"title": "Machine Learning Specialisation", "platform": "Coursera (Andrew Ng)", "duration": "60 hrs", "priority": "High"},
        "intermediate": {"title": "Hands-On ML with Scikit-Learn", "platform": "Book + GitHub", "duration": "Self-paced", "priority": "High"},
        "advanced": {"title": "Deep Learning Specialisation", "platform": "Coursera", "duration": "80 hrs", "priority": "High"},
    },
    "Azure": {
        "beginner": {"title": "Azure Fundamentals AZ-900", "platform": "Microsoft Learn", "duration": "10 hrs", "priority": "High"},
        "intermediate": {"title": "Azure AI Engineer AI-102", "platform": "Microsoft Learn", "duration": "40 hrs", "priority": "High"},
        "advanced": {"title": "Azure Solutions Architect AZ-305", "platform": "Microsoft Learn", "duration": "50 hrs", "priority": "Medium"},
    },
    "Docker": {
        "beginner": {"title": "Docker & Kubernetes Essentials", "platform": "Udemy", "duration": "15 hrs", "priority": "High"},
        "intermediate": {"title": "Docker Certified Associate", "platform": "A Cloud Guru", "duration": "25 hrs", "priority": "Medium"},
        "advanced": {"title": "Kubernetes in Production", "platform": "Linux Foundation", "duration": "35 hrs", "priority": "Medium"},
    },
    "SQL": {
        "beginner": {"title": "SQL Fundamentals", "platform": "Codecademy", "duration": "10 hrs", "priority": "High"},
        "intermediate": {"title": "Advanced SQL for Data Analysis", "platform": "Mode Analytics", "duration": "15 hrs", "priority": "High"},
        "advanced": {"title": "Database Performance Tuning", "platform": "Pluralsight", "duration": "20 hrs", "priority": "Medium"},
    },
    "TensorFlow": {
        "beginner": {"title": "TensorFlow Developer Certificate", "platform": "Coursera", "duration": "50 hrs", "priority": "High"},
        "intermediate": {"title": "Practical Deep Learning", "platform": "Fast.ai", "duration": "40 hrs", "priority": "High"},
        "advanced": {"title": "TensorFlow Advanced Techniques", "platform": "Coursera", "duration": "40 hrs", "priority": "Medium"},
    },
    "MLOps": {
        "beginner": {"title": "MLOps Fundamentals", "platform": "Coursera", "duration": "20 hrs", "priority": "High"},
        "intermediate": {"title": "MLflow & Model Serving", "platform": "Databricks Academy", "duration": "15 hrs", "priority": "High"},
        "advanced": {"title": "Production ML Systems", "platform": "Google Cloud Skills Boost", "duration": "30 hrs", "priority": "High"},
    },
}

CERTIFICATIONS_BY_ROLE = {
    "Machine Learning Engineer": [
        "Microsoft Certified: Azure AI Engineer Associate (AI-102)",
        "TensorFlow Developer Certificate",
        "AWS Certified Machine Learning - Specialty",
        "Google Professional Machine Learning Engineer",
    ],
    "Data Scientist": [
        "Microsoft Certified: Azure Data Scientist Associate (DP-100)",
        "IBM Data Science Professional Certificate",
        "Databricks Certified Associate Developer for Apache Spark",
    ],
    "Cloud Architect": [
        "Microsoft Certified: Azure Solutions Architect Expert (AZ-305)",
        "AWS Solutions Architect Professional",
        "Google Cloud Professional Cloud Architect",
    ],
    "DevOps Engineer": [
        "Microsoft Certified: DevOps Engineer Expert (AZ-400)",
        "Certified Kubernetes Administrator (CKA)",
        "HashiCorp Certified: Terraform Associate",
    ],
}


def _static_recommendations(missing_skills: List[str], target_role: str) -> dict:
    """Generate learning recommendations from the static catalogue."""
    courses = {"beginner": [], "intermediate": [], "advanced": []}

    for skill in missing_skills[:8]:  # limit to 8 skills
        entry = LEARNING_CATALOGUE.get(skill)
        if entry:
            for level in ("beginner", "intermediate", "advanced"):
                c = entry.get(level)
                if c:
                    courses[level].append({**c, "skill": skill})
        else:
            # Generic fallback
            courses["beginner"].append({
                "title": f"{skill} Fundamentals",
                "platform": "LinkedIn Learning",
                "duration": "10-20 hrs",
                "priority": "Medium",
                "skill": skill,
            })

    certifications = CERTIFICATIONS_BY_ROLE.get(target_role, [
        "Microsoft Certified: Azure Fundamentals (AZ-900)",
        "Google Career Certificate (role-specific)",
    ])

    return {
        "target_role": target_role,
        "courses": courses,
        "certifications": certifications,
        "recommendation_source": "catalogue",
    }


def generate_learning_recommendations(
    name: str,
    department: str,
    target_role: str,
    missing_skills: List[str],
    experience: str = "Mid-level",
) -> dict:
    """
    Generate a full learning path using the LLM (with static fallback).
    """
    logger.info(f"Generating learning recommendations for {name} → {target_role}")

    prompt = LEARNING_RECOMMENDATION_PROMPT.format(
        name=name,
        department=department,
        target_role=target_role,
        missing_skills=", ".join(missing_skills),
        experience=experience,
    )

    llm = get_llm(temperature=0.5)
    try:
        if hasattr(llm, "predict"):
            raw = llm.predict(prompt)
        elif hasattr(llm, "invoke"):
            resp = llm.invoke(prompt)
            raw = resp.content if hasattr(resp, "content") else str(resp)
        else:
            raw = str(llm(prompt))

        start = raw.find("{")
        end = raw.rfind("}") + 1
        if start != -1 and end > start:
            result = json.loads(raw[start:end])
            result["recommendation_source"] = "llm"
            return result
    except Exception as e:
        logger.warning(f"LLM learning recommendation failed ({e}), using catalogue.")

    return _static_recommendations(missing_skills, target_role)
