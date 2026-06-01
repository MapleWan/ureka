"""Embedding 相关 Pydantic schema。"""

from datetime import datetime

from pydantic import BaseModel, Field


class NoteEmbeddingResponse(BaseModel):
    """单条 embedding 记录的响应。"""

    id: str
    note_id: str
    chunk_index: int
    model: str
    token_count: int
    created_at: datetime

    model_config = {"from_attributes": True, "coerce_numbers_to_str": True}


class EmbeddingRegenerateRequest(BaseModel):
    """全量重建 embedding 的请求参数。"""

    note_id: str | None = Field(
        default=None, description="指定笔记 ID 重建单个笔记的 embedding，留空则全量重建"
    )
    model: str | None = Field(
        default=None, description="重建时使用的新模型名称，留空则使用当前配置的模型"
    )
