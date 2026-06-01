"""Attachment SQLAlchemy model."""

import uuid
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Attachment(Base):
    """Uploaded file attachment model.

    Files are stored on the filesystem at /data/attachments/<user_id>/<uuid>.<ext>.
    MD5 hash enables user-scoped deduplication — duplicate uploads
    reuse the same filesystem file but create new DB records.
    """

    __tablename__ = "attachments"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    note_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("notes.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    filename: Mapped[str] = mapped_column(
        String(500), nullable=False
    )
    original_name: Mapped[str] = mapped_column(
        String(500), nullable=False
    )
    mime_type: Mapped[str] = mapped_column(
        String(200), nullable=False
    )
    size: Mapped[int] = mapped_column(
        BigInteger, nullable=False
    )
    md5_hash: Mapped[str] = mapped_column(
        String(32), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    user: Mapped["User"] = relationship("User")  # noqa: F821
    note: Mapped["Note | None"] = relationship("Note")  # noqa: F821

    def __repr__(self) -> str:
        return (
            f"<Attachment(id={self.id}, "
            f"original_name={self.original_name!r}, "
            f"mime_type={self.mime_type!r})>"
        )
