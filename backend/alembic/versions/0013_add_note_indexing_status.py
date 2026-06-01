"""add_note_indexing_status

Revision ID: 0013
Revises: 0012
Create Date: 2026-06-01
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0013"
down_revision: Union[str, None] = "0012"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("notes", sa.Column(
        "indexing_status", sa.String(20), nullable=False,
        server_default=sa.text("'pending'"),
        comment="索引进度: indexed / pending / failed / not_indexed"
    ))


def downgrade() -> None:
    op.drop_column("notes", "indexing_status")
