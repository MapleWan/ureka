"""add_note_indexing_error

Revision ID: 0014
Revises: 0013
Create Date: 2026-06-01
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0014"
down_revision: Union[str, None] = "0013"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("notes", sa.Column(
        "indexing_error", sa.Text(), nullable=True,
        comment="最近一次索引失败的错误详情"
    ))


def downgrade() -> None:
    op.drop_column("notes", "indexing_error")
