"""Note request/response schemas."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class NoteCreate(BaseModel):
    """Request schema for creating a note."""

    title: str = Field(default="Untitled", max_length=500)
    content: str = Field(default="", max_length=100000)


class NoteUpdate(BaseModel):
    """Request schema for updating a note (partial update)."""

    title: str | None = Field(default=None, max_length=500)
    content: str | None = Field(default=None, max_length=100000)


class NoteListItem(BaseModel):
    """Response schema for note list items (no content)."""

    id: str
    title: str
    excerpt: str
    word_count: int
    is_pinned: bool
    is_archived: bool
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
