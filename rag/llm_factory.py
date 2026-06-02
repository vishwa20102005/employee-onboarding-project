"""
llm_factory.py
──────────────
Central factory that returns the correct LLM / Embeddings object:
  • Azure OpenAI  (if AZURE_OPENAI_API_KEY is set)
  • Standard OpenAI (if OPENAI_API_KEY is set)
  • Mock (FakeListLLM + deterministic embeddings) for demo / CI

This keeps all other modules dependency-free from the provider choice.
"""

import logging
from typing import List

from backend.config import settings

logger = logging.getLogger(__name__)


# ── LLM ───────────────────────────────────────────────────────────────────────
def get_llm(temperature: float = 0.3, streaming: bool = False):
    """Return an LLM instance based on current configuration."""
    if settings.AZURE_OPENAI_API_KEY and settings.AZURE_OPENAI_ENDPOINT:
        from langchain_openai import AzureChatOpenAI
        logger.info("Using Azure OpenAI LLM.")
        return AzureChatOpenAI(
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            azure_deployment=settings.AZURE_OPENAI_CHAT_DEPLOYMENT,
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version=settings.AZURE_OPENAI_API_VERSION,
            temperature=temperature,
            streaming=streaming,
        )
    elif settings.OPENAI_API_KEY:
        from langchain_openai import ChatOpenAI
        logger.info("Using OpenAI LLM.")
        return ChatOpenAI(
            api_key=settings.OPENAI_API_KEY,
            model="gpt-4",
            temperature=temperature,
            streaming=streaming,
        )
    else:
        # Mock mode: returns predictable responses for demo / testing
        logger.warning("No API keys found — using Mock LLM. Set AZURE_OPENAI_API_KEY or OPENAI_API_KEY in .env.")
        from langchain_community.llms.fake import FakeListLLM
        mock_responses = [
            (
                "Based on our company policy, I'm glad to help you with your question. "
                "Please refer to the HR handbook for the official policy details. "
                "For specific questions, feel free to contact the HR department at hr@company.com."
            )
        ] * 100
        return FakeListLLM(responses=mock_responses)


# ── Embeddings ─────────────────────────────────────────────────────────────────
def get_embeddings():
    """Return an Embeddings instance based on current configuration."""
    if settings.AZURE_OPENAI_API_KEY and settings.AZURE_OPENAI_ENDPOINT:
        from langchain_openai import AzureOpenAIEmbeddings
        logger.info("Using Azure OpenAI Embeddings.")
        return AzureOpenAIEmbeddings(
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            azure_deployment=settings.AZURE_OPENAI_EMBEDDINGS_DEPLOYMENT,
            api_key=settings.AZURE_OPENAI_API_KEY,
            api_version=settings.AZURE_OPENAI_API_VERSION,
        )
    elif settings.OPENAI_API_KEY:
        from langchain_openai import OpenAIEmbeddings
        logger.info("Using OpenAI Embeddings.")
        return OpenAIEmbeddings(api_key=settings.OPENAI_API_KEY)
    else:
        logger.warning("No API keys found — using Mock Embeddings (random vectors).")
        from langchain_community.embeddings import FakeEmbeddings
        return FakeEmbeddings(size=1536)


# ── Prompt helpers ─────────────────────────────────────────────────────────────
HR_SYSTEM_PROMPT = """You are an expert HR Onboarding Assistant for {company_name}.
Your role is to help new employees navigate company policies, procedures, and resources.

Guidelines:
- Answer questions based ONLY on the provided context from company documents.
- If the context does not contain sufficient information, say: "I don't have enough information in our current knowledge base to answer that. Please contact HR directly at hr@company.com."
- Always be professional, welcoming, and helpful.
- Cite the source document when relevant.
- Keep answers concise but complete.

Context from company documents:
{context}

Chat History:
{chat_history}
"""

ONBOARDING_PLAN_PROMPT = """You are an expert HR consultant creating a personalized 30-60-90 day onboarding plan.

Employee Details:
- Name: {name}
- Role: {role}
- Department: {department}
- Experience Level: {experience}
- Current Skills: {skills}

Create a detailed, structured onboarding plan with:
1. **First 30 Days** (Foundation & Orientation)
2. **Days 31-60** (Learning & Integration)
3. **Days 61-90** (Ownership & Contribution)

Each phase should include:
- Key objectives (3-5 bullet points)
- Daily/weekly tasks
- People to meet
- Resources to study
- Milestones to achieve

Format the response as structured JSON with phases as keys.
"""

SKILL_GAP_PROMPT = """You are an expert career development advisor and technical skill assessor.

Employee Profile:
- Current Skills: {current_skills}
- Target Role: {target_role}
- Experience Level: {experience}

Analyze the skill gap and provide:
1. Skills they already have that are relevant
2. Critical missing skills (must-have)
3. Nice-to-have skills
4. Estimated skill match percentage (0-100)
5. Recommended learning path priority

Format as structured JSON.
"""

LEARNING_RECOMMENDATION_PROMPT = """You are an expert learning and development consultant.

Employee Profile:
- Name: {name}
- Department: {department}
- Target Role: {target_role}
- Missing Skills: {missing_skills}
- Experience Level: {experience}

Recommend a comprehensive learning path including:
1. Beginner courses (for foundational gaps)
2. Intermediate courses (for core skill development)
3. Advanced courses (for expertise)
4. Relevant certifications (especially Azure/cloud certifications where applicable)
5. Internal resources to explore

For each recommendation, provide:
- Course/resource name
- Platform (Coursera, Udemy, Microsoft Learn, LinkedIn Learning, etc.)
- Estimated duration
- Priority (High/Medium/Low)
- Why it's relevant

Format as structured JSON.
"""

MENTOR_MATCHING_PROMPT = """You are an expert mentor-mentee matching consultant.

Mentee Profile:
- Name: {mentee_name}
- Department: {department}
- Skills: {skills}
- Target Role: {target_role}
- Experience Level: {experience}

Available Mentors:
{mentors_list}

Analyze and rank the top 5 mentors based on:
1. Skill complementarity (mentor has skills mentee needs)
2. Department alignment
3. Experience gap (mentor should have significantly more experience)
4. Availability

For each recommended mentor provide:
- Rank (1-5)
- Mentor name
- Matching score (0-100)
- Key reasons for recommendation
- Suggested focus areas

Format as structured JSON.
"""
