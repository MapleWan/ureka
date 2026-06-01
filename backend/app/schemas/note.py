"""Note request/response schemas."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class NoteCreate(BaseModel):
    """Request schema for creating a note."""

    title: str = Field(default="Untitled", max_length=500)
    content: str = Field(default="", max_length=100000)
    tag_ids: list[str] | None = Field(default=None)
    category_id: str | None = Field(default=None)
    is_indexed: bool = Field(default=True, description="是否参与全文搜索和 AI 索引")


class NoteUpdate(BaseModel):
    """Request schema for updating a note (partial update)."""

    title: str | None = Field(default=None, max_length=500)
    content: str | None = Field(default=None, max_length=100000)
    tag_ids: list[str] | None = Field(default=None)
    category_id: str | None = Field(default=None)
    is_indexed: bool | None = Field(default=None, description="是否参与全文搜索和 AI 索引")


class NoteListItem(BaseModel):
    """Response schema for note list items (no content)."""

    id: str
    title: str
    excerpt: str
    word_count: int
    is_pinned: bool
    is_archived: bool
    is_indexed: bool = True
    indexing_status: str = "pending"
    indexing_error: str | None = None
    tags: list["TagResponse"] = []
    category: "CategoryResponse | None" = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True, "coerce_numbers_to_str": True}

    @field_validator("id", mode="before")
    @classmethod
    def coerce_id(cls, v: object) -> str:
        return str(v)


class NoteResponse(BaseModel):
    """Response schema for a single note (with content)."""

    id: str
    title: str
    content: str
    excerpt: str
    word_count: int
    is_pinned: bool
    is_archived: bool
    is_indexed: bool = True
    indexing_status: str = "pending"
    indexing_error: str | None = None
    tags: list["TagResponse"] = []
    category: "CategoryResponse | None" = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True, "coerce_numbers_to_str": True}

    @field_validator("id", mode="before")
    @classmethod
    def coerce_id(cls, v: object) -> str:
        return str(v)


class NoteListResponse(BaseModel):
    """Response schema for paginated note list."""

    items: list[NoteListItem]
    total: int
    page: int
    page_size: int


# Late imports to resolve forward references
from app.schemas.tag import TagResponse  # noqa: E402
from app.schemas.category import CategoryResponse  # noqa: E402
NoteListItem.model_rebuild()
NoteResponse.model_rebuild()
