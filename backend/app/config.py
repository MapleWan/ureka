"""Application configuration via pydantic-settings.

Reads configuration from .env file and environment variables.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from .env and environment."""

    # ── Database ────────────────────────────────────────────────────────
    DATABASE_URL: str = "postgresql+asyncpg://ureka:ureka_dev@db:5432/ureka"

    # ── Redis ───────────────────────────────────────────────────────────
    REDIS_URL: str = "redis://redis:6379/0"

    # ── Security ────────────────────────────────────────────────────────
    SECRET_KEY: str = "change-me-to-a-random-secret-key"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ── CORS ────────────────────────────────────────────────────────────
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    # ── Data Storage ────────────────────────────────────────────────────
    DATA_DIR: str = "./data"

    # ── AI Provider (Phase 8+) ──────────────────────────────────────────
    AI_PROVIDER: str = "openai"
    AI_API_KEY: str = ""
    AI_BASE_URL: str = "https://api.openai.com/v1"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    CHAT_MODEL: str = "gpt-4o-mini"

    # ── Discovery Engine (Phase 8+) ────────────────────────────────────
    DISCOVERY_DECAY_LAMBDA: float = 0.01
    DISCOVERY_FUSION_ALPHA: float = 0.5
    DISCOVERY_FUSION_BETA: float = 0.3
    DISCOVERY_FUSION_GAMMA: float = 0.2

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
