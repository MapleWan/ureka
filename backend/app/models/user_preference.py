"""UserPreference SQLAlchemy model."""

import uuid

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class UserPreference(Base):
    """User preferences model — theme, language, AI chat & embedding config."""

    __tablename__ = "user_preferences"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    theme: Mapped[str] = mapped_column(
        String(10), default="auto", nullable=False
    )  # light, dark, auto
    language: Mapped[str] = mapped_column(
        String(10), default="zh-CN", nullable=False
    )

    # ── Chat / LLM 配置 ─────────────────────────────────────────────────
    chat_provider: Mapped[str] = mapped_column(
        String(50), default="openai", nullable=False
    )
    chat_api_key: Mapped[str] = mapped_column(
        String(500), default="", nullable=False
    )
    chat_base_url: Mapped[str] = mapped_column(
        String(500), default="", nullable=False
    )
    chat_model: Mapped[str] = mapped_column(
        String(100), default="", nullable=False
    )

    # ── Embedding 配置 ───────────────────────────────────────────────────
    embed_provider: Mapped[str] = mapped_column(
        String(50), default="openai", nullable=False
    )
    embed_api_key: Mapped[str] = mapped_column(
        String(500), default="", nullable=False
    )
    embed_base_url: Mapped[str] = mapped_column(
        String(500), default="", nullable=False
    )
    embed_model: Mapped[str] = mapped_column(
        String(100), default="", nullable=False
    )

    # ── 其他 ────────────────────────────────────────────────────────────
    daily_discovery_enabled: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )
