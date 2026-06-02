import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # App Settings
    APP_NAME: str = "AI Employee Onboarding Copilot"
    DEBUG: bool = True
    API_PREFIX: str = "/api"

    # Database
    # Default to a local SQLite database for easy testing, but support PostgreSQL if provided
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./onboarding.db")

    # Security
    JWT_SECRET: str = os.getenv("JWT_SECRET", "super_secret_enterprise_grade_key_1234567890_change_me")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Azure OpenAI (Primary AI Engine)
    AZURE_OPENAI_API_KEY: str = os.getenv("AZURE_OPENAI_API_KEY", "")
    AZURE_OPENAI_ENDPOINT: str = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    AZURE_OPENAI_API_VERSION: str = os.getenv("AZURE_OPENAI_API_VERSION", "2023-05-15")
    
    # Model Deployments / Names
    AZURE_OPENAI_CHAT_DEPLOYMENT: str = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4")
    AZURE_OPENAI_EMBEDDINGS_DEPLOYMENT: str = os.getenv("AZURE_OPENAI_EMBEDDINGS_DEPLOYMENT", "text-embedding-ada-002")

    # Standard OpenAI Fallback (if Azure is not configured but standard is available)
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

    # Mock AI Mode: If True, uses mock generator models when keys are missing.
    # This allows running the app and showing features without configuring external APIs.
    @property
    def is_mock_ai_mode(self) -> bool:
        return not (self.AZURE_OPENAI_API_KEY or self.OPENAI_API_KEY)

    # SMTP Settings for Emails (Optional, defaults to console log/mock)
    SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: str = os.getenv("SMTP_USER", "onboarding-copilot@company.com")
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
    SMTP_FROM_EMAIL: str = os.getenv("SMTP_FROM_EMAIL", "onboarding-copilot@company.com")

    # Document upload storage settings
    UPLOAD_DIR: str = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "documents")
    VECTOR_DB_DIR: str = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "vectorstore")

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()

# Ensure critical directories exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.VECTOR_DB_DIR, exist_ok=True)
