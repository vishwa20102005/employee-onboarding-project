"""
skill_gap_engine.py
────────────────────
Analyses the gap between an employee's current skills and a target role.
Uses LLM for intelligent analysis + a deterministic fallback.
"""

import json
import logging
from typing import List
from rag.llm_factory import get_llm, SKILL_GAP_PROMPT

logger = logging.getLogger(__name__)

# ── Role → Required skills knowledge base (fallback / seed data) ──────────────
ROLE_SKILLS_DB: dict = {
    "Machine Learning Engineer": [
        "Python", "TensorFlow", "PyTorch", "Scikit-learn", "Deep Learning",
        "NLP", "MLOps", "Docker", "Kubernetes", "Azure ML", "Statistics",
        "Data Preprocessing", "Feature Engineering", "Model Deployment",
    ],
    "Data Scientist": [
        "Python", "R", "SQL", "Statistics", "Machine Learning", "Data Visualization",
        "Pandas", "NumPy", "Matplotlib", "Tableau", "Power BI", "A/B Testing",
    ],
    "Software Engineer": [
        "Python", "Java", "JavaScript", "REST APIs", "Microservices", "Docker",
        "Kubernetes", "CI/CD", "Git", "SQL", "System Design", "Testing",
    ],
    "Data Engineer": [
        "Python", "SQL", "Spark", "Kafka", "Airflow", "dbt", "Azure Data Factory",
        "Databricks", "Data Warehousing", "ETL", "Hadoop",
    ],
    "DevOps Engineer": [
        "Docker", "Kubernetes", "Terraform", "Ansible", "Jenkins", "GitHub Actions",
        "Azure DevOps", "Linux", "Bash", "Python", "Monitoring", "CI/CD",
    ],
    "Cloud Architect": [
        "Azure", "AWS", "GCP", "Terraform", "Networking", "Security",
        "IAM", "Kubernetes", "Microservices", "Cost Optimization",
    ],
    "AI Engineer": [
        "Python", "LangChain", "OpenAI API", "Azure OpenAI", "RAG", "Vector Databases",
        "NLP", "Prompt Engineering", "FastAPI", "Docker",
    ],
    "Full Stack Developer": [
        "JavaScript", "TypeScript", "React", "Node.js", "Python", "REST APIs",
        "SQL", "NoSQL", "Docker", "Git", "CSS", "HTML",
    ],
}


def _deterministic_gap(current_skills: List[str], target_role: str) -> dict:
    """Rule-based skill gap when LLM is unavailable."""
    required = ROLE_SKILLS_DB.get(target_role, [
        "Communication", "Problem Solving", "Domain Knowledge",
        "Documentation", "Collaboration",
    ])

    current_normalized = [s.lower().strip() for s in current_skills]
    required_normalized = [r.lower().strip() for r in required]

    matched = [r for r in required if r.lower() in current_normalized]
    missing = [r for r in required if r.lower() not in current_normalized]

    match_pct = round(len(matched) / len(required) * 100, 1) if required else 0.0

    return {
        "target_role": target_role,
        "current_skills": current_skills,
        "matched_skills": matched,
        "missing_critical": missing[:5],
        "missing_nice_to_have": missing[5:],
        "skill_match_percentage": match_pct,
        "priority_skills": missing[:3],
        "analysis_source": "rule_based",
    }


def analyze_skill_gap(
    current_skills: List[str],
    target_role: str,
    experience: str = "Mid-level",
) -> dict:
    """
    Analyse skill gap using LLM (with deterministic fallback).
    Returns a structured gap report dict.
    """
    logger.info(f"Analysing skill gap for role: {target_role}")

    prompt = SKILL_GAP_PROMPT.format(
        current_skills=", ".join(current_skills),
        target_role=target_role,
        experience=experience,
    )

    llm = get_llm(temperature=0.2)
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
            result["analysis_source"] = "llm"
            return result
    except Exception as e:
        logger.warning(f"LLM skill gap analysis failed ({e}), using rule-based fallback.")

    return _deterministic_gap(current_skills, target_role)
