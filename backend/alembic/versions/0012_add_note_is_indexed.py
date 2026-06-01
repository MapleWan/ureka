"""add_note_is_indexed

Revision ID: 0012
Revises: 0011
Create Date: 2026-06-01
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0012"
down_revision: Union[str, None] = "0011"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("notes", sa.Column(
        "is_indexed", sa.Boolean(), nullable=False,
        server_default=sa.text("TRUE"),
        comment="是否参与全文搜索和 AI 索引"
    ))


def downgrade() -> None:
    op.drop_column("notes", "is_indexed")
