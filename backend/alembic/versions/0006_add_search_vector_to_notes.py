"""add_search_vector_to_notes

Revision ID: 0006
Revises: 0005
Create Date: 2026-06-01
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0006"
down_revision: Union[str, None] = "0005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """为 notes 表添加 search_vector tsvector 列和 GIN 索引。"""
    # 添加 tsvector 列（初始为空，后续由 service 层填充）
    op.add_column(
        "notes",
        sa.Column(
            "search_vector",
            postgresql.TSVECTOR,
            nullable=True,
        ),
    )
    # 创建 GIN 索引
    op.create_index(
        "idx_notes_search_vector",
        "notes",
        ["search_vector"],
        postgresql_using="gin",
    )


def downgrade() -> None:
    """移除 search_vector 列和索引。"""
    op.drop_index("idx_notes_search_vector", table_name="notes", postgresql_using="gin")
    op.drop_column("notes", "search_vector")
