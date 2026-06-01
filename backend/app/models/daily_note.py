"""DailyNote SQLAlchemy model."""

import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class DailyNote(Base):
    """Daily note (journal) — one entry per user per day.

    Unlike regular notes, daily notes are keyed by date rather than title.
    Each (user_id, date) combination is unique.
    """

    __tablename__ = "daily_notes"
    __table_args__ = (
        UniqueConstraint("user_id", "date", name="uq_daily_notes_user_date"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    date: Mapped[date] = mapped_column(
        Date, nullable=False
    )
    content: Mapped[str] = mapped_column(
        Text, nullable=False, default=""
    )
    mood: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )
    ai_summary: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships
    user: Mapped["User"] = relationship("User")  # noqa: F821

    def __repr__(self) -> str:
        return f"<DailyNote(id={self.id}, date={self.date!r}, mood={self.mood!r})>"
