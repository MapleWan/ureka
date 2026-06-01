"""expand_user_preferences_ai_fields

Revision ID: 0010
Revises: 0009
Create Date: 2026-06-01
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0010"
down_revision: Union[str, None] = "0009"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """扩展 user_preferences 表 AI 配置字段。"""
    # 添加 ai_provider 列（如果尚不存在）
    op.add_column("user_preferences", sa.Column(
        "ai_provider", sa.String(50), nullable=False, server_default=sa.text("'openai'")
    ))

    # 添加其他新列
    op.add_column("user_preferences", sa.Column(
        "ai_api_key", sa.String(500), nullable=False, server_default=sa.text("''")
    ))
    op.add_column("user_preferences", sa.Column(
        "ai_base_url", sa.String(500), nullable=False, server_default=sa.text("''")
    ))
    op.add_column("user_preferences", sa.Column(
        "ai_chat_model", sa.String(100), nullable=False, server_default=sa.text("''")
    ))
    op.add_column("user_preferences", sa.Column(
        "ai_embed_model", sa.String(100), nullable=False, server_default=sa.text("''")
    ))

    # 尝试移除旧的 default_ai_model 列（如果存在）
    try:
        op.drop_column("user_preferences", "default_ai_model")
    except Exception:
        pass  # 列可能不存在


def downgrade() -> None:
    """回滚 AI 配置字段。"""
    op.add_column("user_preferences", sa.Column(
        "default_ai_model", sa.String(50), nullable=False,
        server_default=sa.text("'gpt-4o-mini'")
    ))
    op.drop_column("user_preferences", "ai_embed_model")
    op.drop_column("user_preferences", "ai_chat_model")
    op.drop_column("user_preferences", "ai_base_url")
    op.drop_column("user_preferences", "ai_api_key")
    op.drop_column("user_preferences", "ai_provider")
