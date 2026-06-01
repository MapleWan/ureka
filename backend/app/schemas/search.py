"""搜索请求/响应 schema。"""

from datetime import datetime

from pydantic import BaseModel, Field


class SearchResultItem(BaseModel):
    """单条搜索结果项。"""

    id: str
    title: str
    excerpt: str
    word_count: int
    tags: list["TagResponse"] = []
    category: "CategoryResponse | None" = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class SearchResponse(BaseModel):
    """搜索响应（含分页）。"""

    items: list[SearchResultItem]
    total: int
    page: int
    page_size: int


# Late imports to resolve forward references
from app.schemas.tag import TagResponse  # noqa: E402
from app.schemas.category import CategoryResponse  # noqa: E402
SearchResultItem.model_rebuild()
SearchResponse.model_rebuild()
