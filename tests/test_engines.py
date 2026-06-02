"""
test_engines.py — Unit tests for the AI engine modules (mock mode).
"""

import pytest
from skill_gap_engine.skill_gap_engine import analyze_skill_gap, _deterministic_gap
from learning_engine.learning_engine import _static_recommendations
from mentor_engine.mentor_engine import _deterministic_match
from onboarding_engine.onboarding_engine import _mock_plan


# ── Skill Gap Engine ──────────────────────────────────────────────────────────
class TestSkillGapEngine:
    def test_deterministic_gap_basic(self):
        result = _deterministic_gap(["Python", "SQL"], "Machine Learning Engineer")
        assert "matched_skills" in result
        assert "missing_critical" in result
        assert "skill_match_percentage" in result
        assert 0 <= result["skill_match_percentage"] <= 100

    def test_skill_gap_python_matched(self):
        result = _deterministic_gap(["Python", "SQL", "TensorFlow"], "Machine Learning Engineer")
        assert "Python" in result["matched_skills"]

    def test_skill_gap_empty_skills(self):
        result = _deterministic_gap([], "Data Scientist")
        assert result["skill_match_percentage"] == 0.0
        assert result["matched_skills"] == []

    def test_skill_gap_unknown_role(self):
        result = _deterministic_gap(["Python"], "Unknown Role XYZ")
        assert "skill_match_percentage" in result

    def test_analyze_skill_gap_mock_mode(self):
        # In mock mode (no API keys) falls back to rule-based
        result = analyze_skill_gap(["Python", "Docker"], "DevOps Engineer")
        assert "skill_match_percentage" in result
        assert isinstance(result["skill_match_percentage"], float)


# ── Learning Engine ───────────────────────────────────────────────────────────
class TestLearningEngine:
    def test_static_recommendations_known_skills(self):
        result = _static_recommendations(["Python", "TensorFlow"], "Machine Learning Engineer")
        assert "courses" in result
        assert "certifications" in result
        assert len(result["courses"]["beginner"]) > 0

    def test_static_recommendations_unknown_skills(self):
        result = _static_recommendations(["SomeFutureSkill"], "Data Scientist")
        assert "courses" in result
        # Should still return something
        all_courses = (
            result["courses"].get("beginner", []) +
            result["courses"].get("intermediate", []) +
            result["courses"].get("advanced", [])
        )
        assert len(all_courses) > 0

    def test_certifications_present(self):
        result = _static_recommendations(["Python"], "Machine Learning Engineer")
        assert len(result["certifications"]) > 0


# ── Mentor Engine ─────────────────────────────────────────────────────────────
class TestMentorEngine:
    SAMPLE_MENTORS = [
        {"id": 1, "mentor_name": "Alice Chen", "department": "Engineering",
         "skills": "Python, TensorFlow, MLOps, Azure ML", "experience": 8,
         "availability": "Available", "email": "alice@company.com"},
        {"id": 2, "mentor_name": "Bob Kumar", "department": "Data Science",
         "skills": "Python, SQL, Machine Learning, NLP", "experience": 6,
         "availability": "Available", "email": "bob@company.com"},
        {"id": 3, "mentor_name": "Carol Smith", "department": "DevOps",
         "skills": "Docker, Kubernetes, Azure, CI/CD", "experience": 10,
         "availability": "Busy", "email": "carol@company.com"},
    ]

    def test_deterministic_match_returns_results(self):
        results = _deterministic_match(
            self.SAMPLE_MENTORS,
            mentee_skills=["Python", "SQL"],
            mentee_missing=["TensorFlow", "MLOps", "NLP"],
            department="Engineering",
            experience_level="Junior",
        )
        assert len(results) > 0
        assert len(results) <= 5

    def test_deterministic_match_ranked(self):
        results = _deterministic_match(
            self.SAMPLE_MENTORS,
            mentee_skills=["Python"],
            mentee_missing=["TensorFlow", "MLOps"],
            department="Engineering",
            experience_level="Junior",
        )
        scores = [r["matching_score"] for r in results]
        assert scores == sorted(scores, reverse=True)

    def test_deterministic_match_empty_mentors(self):
        results = _deterministic_match(
            [], ["Python"], ["TensorFlow"], "Engineering", "Junior"
        )
        assert results == []


# ── Onboarding Engine ─────────────────────────────────────────────────────────
class TestOnboardingEngine:
    def test_mock_plan_structure(self):
        plan = _mock_plan("Alice", "Data Scientist", "Analytics")
        assert "day_1_30" in plan
        assert "day_31_60" in plan
        assert "day_61_90" in plan
        assert plan["employee"]["name"] == "Alice"

    def test_mock_plan_has_objectives(self):
        plan = _mock_plan("Bob", "Engineer", "Engineering")
        assert len(plan["day_1_30"]["objectives"]) > 0
        assert len(plan["day_31_60"]["objectives"]) > 0
        assert len(plan["day_61_90"]["objectives"]) > 0
