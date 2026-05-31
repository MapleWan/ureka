"""Tag request/response schemas."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class TagCreate(BaseModel):
    """Request schema for creating a tag."""

    name: str = Field(min_length=1, max_length=100)
    color: str = Field(
        default="#3B82F6",
        pattern=r"^#[0-9A-Fa-f]{6}$",
        description="Hex color code (e.g. #3B82F6)",
    )
    description: str | None = Field(default=None, max_length=500)


class TagUpdate(BaseModel):
    """Request schema for updating a tag (partial update)."""

    name: str | None = Field(default=None, min_length=1, max_length=100)
    color: str | None = Field(
        default=None, pattern=r"^#[0-9A-Fa-f]{6}$"
    )
    description: str | None = Field(default=None, max_length=500)


class TagResponse(BaseModel):
    """Response schema for a tag."""

    id: str
    name: str
    color: str
    description: str | None
    note_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True, "coerce_numbers_to_str": True}

    @field_validator("id", mode="before")
    @classmethod
    def coerce_id(cls, v: object) -> str:
        return str(v)
