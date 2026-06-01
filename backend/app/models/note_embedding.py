"""Note Embedding model — pgvector-backed vector storage for semantic search."""

import uuid
from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class NoteEmbedding(Base):
    """笔记向量嵌入 — 存储每篇笔记的文本 chunk 对应的 embedding 向量。"""

    __tablename__ = "note_embeddings"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=func.gen_random_uuid(),
    )
    note_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("notes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    chunk_index: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="分块序号（从 0 开始）"
    )
    embedding: Mapped[list[float]] = mapped_column(
        Vector(), nullable=False, comment="向量嵌入（按模型自适应维度）"
    )
    model: Mapped[str] = mapped_column(
        String(100), nullable=False, default="", comment="生成嵌入的模型名称"
    )
    token_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="chunk 的 token 数量"
    )
    content: Mapped[str] = mapped_column(
        Text, nullable=False, default="", comment="该 chunk 的原始文本内容"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    def __repr__(self) -> str:
        return (
            f"<NoteEmbedding(id={self.id}, note_id={self.note_id}, "
            f"chunk_index={self.chunk_index}, model={self.model!r})>"
        )
