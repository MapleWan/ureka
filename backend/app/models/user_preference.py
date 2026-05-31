"""UserPreference SQLAlchemy model."""

import uuid

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class UserPreference(Base):
    """User preferences model — theme, language, AI model, etc."""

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
    default_ai_model: Mapped[str] = mapped_column(
        String(50), default="gpt-4o-mini", nullable=False
    )
    daily_discovery_enabled: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
    )
