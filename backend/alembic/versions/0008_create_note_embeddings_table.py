"""create_note_embeddings_table

Revision ID: 0008
Revises: 0007
Create Date: 2026-06-01
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from pgvector.sqlalchemy import Vector

revision: str = "0008"
down_revision: Union[str, None] = "0007"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """创建 note_embeddings 表并建立 IVFFlat 索引。"""
    # 确保 pgvector 扩展已启用
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.create_table(
        "note_embeddings",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column(
            "note_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("notes.id", ondelete="CASCADE"),
            nullable=False,
            index=True,
        ),
        sa.Column(
            "chunk_index",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
            comment="分块序号（从 0 开始）",
        ),
        sa.Column(
            "embedding",
            Vector(1536),
            nullable=False,
            comment="向量嵌入（默认 1536 维）",
        ),
        sa.Column(
            "model",
            sa.String(100),
            nullable=False,
            server_default=sa.text("''"),
            comment="生成嵌入的模型名称",
        ),
        sa.Column(
            "token_count",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
            comment="chunk 的 token 数量",
        ),
        sa.Column(
            "content",
            sa.Text(),
            nullable=False,
            server_default=sa.text("''"),
            comment="该 chunk 的原始文本内容",
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
    )

    # 创建 IVFFlat 索引加速向量检索
    # 注意：IVFFlat 索引需要一定量的数据才能有效训练，创建时使用 lists=100
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_note_embeddings_embedding_ivfflat
        ON note_embeddings
        USING ivfflat (embedding vector_cosine_ops)
        WITH (lists = 100)
        """
    )


def downgrade() -> None:
    """移除 note_embeddings 表。"""
    op.drop_index(
        "idx_note_embeddings_embedding_ivfflat",
        table_name="note_embeddings",
        if_exists=True,
    )
    op.drop_table("note_embeddings")
