"""ChatMessage model — AI 对话消息。"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class ChatMessage(Base):
    """对话消息 — 存储每轮对话的用户/AI 消息。"""

    __tablename__ = "chat_messages"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=func.gen_random_uuid(),
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("chat_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role: Mapped[str] = mapped_column(
        String(20), nullable=False, comment="角色：user / assistant / system"
    )
    content: Mapped[str] = mapped_column(
        Text, nullable=False, default="", comment="消息文本内容"
    )
    references: Mapped[dict | None] = mapped_column(
        JSONB, nullable=True, comment="引用的笔记 ID 和标题列表"
    )
    token_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, comment="消息 token 估算数"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships
    session: Mapped["ChatSession"] = relationship(
        "ChatSession", back_populates="messages"
    )

    def __repr__(self) -> str:
        return (
            f"<ChatMessage(id={self.id}, session_id={self.session_id}, "
            f"role={self.role!r})>"
        )
