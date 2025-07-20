"""Application configuration using pydantic-settings."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    OPENAI_API_KEY: str = ""
    OPENAI_BASE_URL: str | None = None
    DEFAULT_MODEL: str = "gpt-4o-mini"
    REDIS_URL: str = "redis://localhost:6379"
    DATABASE_URL: str = "sqlite+aiosqlite:///./swarm.db"
    CHROMA_DIR: str = "./chroma_data"
    MAX_WORKERS: int = 5
    MAX_ITERATIONS: int = 3

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


def get_settings() -> Settings:
    """Return application settings instance."""
    return Settings()
