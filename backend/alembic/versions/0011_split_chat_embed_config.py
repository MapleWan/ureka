"""split_chat_embed_config

Revision ID: 0011
Revises: 0010
Create Date: 2026-06-01
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "0011"
down_revision: Union[str, None] = "0010"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """将 AI 配置拆分为独立的 Chat 和 Embedding 配置。"""
    # ── Chat 配置 ────────────────────────────────────────────────
    op.alter_column("user_preferences", "ai_provider",
                    new_column_name="chat_provider")
    op.alter_column("user_preferences", "ai_api_key",
                    new_column_name="chat_api_key")
    op.alter_column("user_preferences", "ai_base_url",
                    new_column_name="chat_base_url")
    op.alter_column("user_preferences", "ai_chat_model",
                    new_column_name="chat_model")

    # ── Embedding 配置（新建列，默认值与 chat 一致） ─────────────
    # 复制 chat 列的默认值
    op.add_column("user_preferences", sa.Column(
        "embed_provider", sa.String(50), nullable=False,
        server_default=sa.text("'openai'")
    ))
    op.add_column("user_preferences", sa.Column(
        "embed_api_key", sa.String(500), nullable=False,
        server_default=sa.text("''")
    ))
    op.add_column("user_preferences", sa.Column(
        "embed_base_url", sa.String(500), nullable=False,
        server_default=sa.text("''")
    ))
    op.add_column("user_preferences", sa.Column(
        "embed_model", sa.String(100), nullable=False,
        server_default=sa.text("''")
    ))

    # 将已有的 chat 配置同步到 embed（单次批量更新）
    op.execute(
        "UPDATE user_preferences SET "
        "embed_provider = chat_provider, "
        "embed_api_key = chat_api_key, "
        "embed_base_url = chat_base_url, "
        "embed_model = chat_model"
    )


def downgrade() -> None:
    """回滚：合并回统一的 AI 配置。"""
    op.drop_column("user_preferences", "embed_model")
    op.drop_column("user_preferences", "embed_base_url")
    op.drop_column("user_preferences", "embed_api_key")
    op.drop_column("user_preferences", "embed_provider")

    op.alter_column("user_preferences", "chat_model",
                    new_column_name="ai_chat_model")
    op.alter_column("user_preferences", "chat_base_url",
                    new_column_name="ai_base_url")
    op.alter_column("user_preferences", "chat_api_key",
                    new_column_name="ai_api_key")
    op.alter_column("user_preferences", "chat_provider",
                    new_column_name="ai_provider")
