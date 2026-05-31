"""Category request/response schemas."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class CategoryCreate(BaseModel):
    """Request schema for creating a category."""

    name: str = Field(min_length=1, max_length=200)
    parent_id: str | None = Field(default=None)
    sort_order: int = Field(default=0, ge=0)


class CategoryUpdate(BaseModel):
    """Request schema for updating a category (partial update)."""

    name: str | None = Field(default=None, min_length=1, max_length=200)
    parent_id: str | None = Field(default=None)
    sort_order: int | None = Field(default=None, ge=0)


class CategoryResponse(BaseModel):
    """Response schema for a single category."""

    id: str
    name: str
    parent_id: str | None = None
    sort_order: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True, "coerce_numbers_to_str": True}

    @field_validator("id", mode="before")
    @classmethod
    def coerce_id(cls, v: object) -> str:
        return str(v)

    @field_validator("parent_id", mode="before")
    @classmethod
    def coerce_parent_id(cls, v: object) -> str | None:
        return str(v) if v is not None else None


class CategoryTreeResponse(CategoryResponse):
    """Response schema for a category node in the tree (includes children)."""

    children: list["CategoryTreeResponse"] = []
