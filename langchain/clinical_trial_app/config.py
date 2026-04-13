"""
Application configuration management.
Loads from environment variables with sensible defaults.
"""

from functools import lru_cache
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Configuration
    app_name: str = "Clinical Trial AI System"
    app_env: str = Field(default="development", env="APP_ENV")
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")

    # Database
    database_url: str = Field(default="postgresql+psycopg://user:password@localhost:5432/clinical_trial_db", env="DATABASE_URL")
    redis_url: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")

    # API Keys
    openai_api_key: str = Field(default="", env="OPENAI_API_KEY")
    anthropic_api_key: str = Field(default="", env="ANTHROPIC_API_KEY")
    pinecone_api_key: str = Field(default="", env="PINECONE_API_KEY")
    pinecone_environment: str = Field(default="us-east-1-aws", env="PINECONE_ENVIRONMENT")

    # Authentication
    secret_key: str = Field(default="dev-secret-key", env="SECRET_KEY")
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(default=7, env="REFRESH_TOKEN_EXPIRE_DAYS")

    # Compliance & Security
    enable_audit_logging: bool = Field(default=True, env="ENABLE_AUDIT_LOGGING")
    pii_masking_enabled: bool = Field(default=True, env="PII_MASKING_ENABLED")
    encryption_key: str = Field(default="local-dev-key", env="ENCRYPTION_KEY")

    # Feature Flags
    enable_mock_ehr: bool = Field(default=True, env="ENABLE_MOCK_EHR")
    enable_real_ehr_integration: bool = Field(default=False, env="ENABLE_REAL_EHR_INTEGRATION")
    ehr_api_url: Optional[str] = Field(default=None, env="EHR_API_URL")

    # LLM Configuration
    default_llm_model: str = Field(default="claude-3-5-sonnet", env="DEFAULT_LLM_MODEL")
    llm_temperature: float = Field(default=0.1, env="LLM_TEMPERATURE")
    llm_max_tokens: int = Field(default=2000, env="LLM_MAX_TOKENS")
    fallback_llm_model: str = Field(default="gpt-4o", env="FALLBACK_LLM_MODEL")

    # Vector Store
    vector_store_index: str = Field(default="clinical-trials", env="VECTOR_STORE_INDEX")
    embedding_model: str = Field(default="text-embedding-3-small", env="EMBEDDING_MODEL")

    # Monitoring
    sentry_dsn: Optional[str] = Field(default=None, env="SENTRY_DSN")
    datadog_api_key: Optional[str] = Field(default=None, env="DATADOG_API_KEY")
    enable_tracing: bool = Field(default=False, env="ENABLE_TRACING")

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
