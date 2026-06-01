"""Note SQLAlchemy model."""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import TSVECTOR, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Note(Base):
    """Note model — core knowledge unit."""

    __tablename__ = "notes"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(
        String(500), nullable=False, default="Untitled"
    )
    content: Mapped[str] = mapped_column(Text, nullable=False, default="")
    excerpt: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    word_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_pinned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_indexed: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False, comment="是否参与全文搜索和 AI 索引"
    )
    indexing_status: Mapped[str] = mapped_column(
        String(20), default="pending", nullable=False,
        comment="索引进度: indexed / pending / failed / not_indexed"
    )
    indexing_error: Mapped[str | None] = mapped_column(
        Text, nullable=True, comment="最近一次索引失败的错误详情"
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    category_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    search_vector: Mapped[str | None] = mapped_column(
        TSVECTOR, nullable=True
    )

    # Relationships
    note_tags: Mapped[list["NoteTag"]] = relationship(
        "NoteTag", back_populates="note", cascade="all, delete-orphan"
    )
    category: Mapped["Category | None"] = relationship(
        "Category"
    )

    @property
    def tags(self) -> list["Tag"]:
        """Bridge: extract Tag objects from NoteTag junction objects.

        Used by Pydantic serialization so the schema field name 'tags'
        maps correctly.
        """
        return [nt.tag for nt in self.note_tags if nt.tag]

    def __repr__(self) -> str:
        return f"<Note(id={self.id}, title={self.title!r})>"
