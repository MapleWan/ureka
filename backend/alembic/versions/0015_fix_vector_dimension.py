"""fix_vector_dimension

移除 note_embeddings.embedding 的固定维度约束，
支持不同 embedding 模型的不同维度（OpenAI=1536, 阿里=1024, Ollama=768 等）。

Revision ID: 0015
Revises: 0014
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

revision: str = "0015"
down_revision: Union[str, None] = "0014"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """将 embedding 列改为无维度限制的 vector 类型。"""
    # 旧 IVFFlat 索引绑定了原来的 1536 维约束，必须先删除。
    op.drop_index(
        "idx_note_embeddings_embedding_ivfflat",
        table_name="note_embeddings",
        if_exists=True,
    )
    # pgvector 支持无维度 vector，便于不同 provider 使用各自维度。
    op.execute("ALTER TABLE note_embeddings ALTER COLUMN embedding TYPE vector")


def downgrade() -> None:
    """恢复为 1536 维（可能导致数据截断）。"""
    op.execute("ALTER TABLE note_embeddings ALTER COLUMN embedding TYPE vector(1536)")
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS idx_note_embeddings_embedding_ivfflat
        ON note_embeddings
        USING ivfflat (embedding vector_cosine_ops)
        WITH (lists = 100)
        """
    )
