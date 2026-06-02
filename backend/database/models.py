import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from backend.database.connection import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    department = Column(String, nullable=False)
    designation = Column(String, nullable=False)
    experience = Column(String, nullable=True) # e.g. "2 years" or "Senior"
    skills = Column(Text, nullable=True) # Comma-separated list of skills
    role = Column(String, default="Employee", nullable=False) # Admin, HR, Employee
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    queries = relationship("Query", back_populates="user", cascade="all, delete-orphan")
    learning_recommendations = relationship("LearningRecommendation", back_populates="user", cascade="all, delete-orphan")
    skill_gap_reports = relationship("SkillGapReport", back_populates="user", cascade="all, delete-orphan")
    onboarding_plans = relationship("OnboardingPlan", back_populates="user", cascade="all, delete-orphan")


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    file_name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    upload_date = Column(DateTime, default=datetime.datetime.utcnow)
    uploaded_by = Column(String, nullable=True)


class Query(Base):
    __tablename__ = "queries"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    sources = Column(Text, nullable=True) # Comma-separated or JSON list of document references
    confidence_score = Column(Float, default=1.0)
    feedback_rating = Column(Integer, nullable=True) # 1 to 5 stars
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationship
    user = relationship("User", back_populates="queries")


class Mentor(Base):
    __tablename__ = "mentors"

    id = Column(Integer, primary_key=True, index=True)
    mentor_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    department = Column(String, nullable=False)
    skills = Column(Text, nullable=False) # Comma-separated skills
    experience = Column(Integer, nullable=False) # Years of experience
    availability = Column(String, default="Available") # Available, Busy


class LearningRecommendation(Base):
    __tablename__ = "learning_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    recommendations = Column(Text, nullable=False) # JSON-encoded recommendations
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationship
    user = relationship("User", back_populates="learning_recommendations")


class SkillGapReport(Base):
    __tablename__ = "skill_gap_reports"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    target_role = Column(String, nullable=False)
    report = Column(Text, nullable=False) # JSON-encoded report
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationship
    user = relationship("User", back_populates="skill_gap_reports")


class OnboardingPlan(Base):
    __tablename__ = "onboarding_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    generated_plan = Column(Text, nullable=False) # JSON-encoded 30-60-90 plan
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationship
    user = relationship("User", back_populates="onboarding_plans")
