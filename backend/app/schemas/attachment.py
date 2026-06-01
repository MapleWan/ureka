"""Attachment request/response schemas."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class AttachmentResponse(BaseModel):
    """Response schema for an attachment."""

    id: str
    filename: str
    original_name: str
    mime_type: str
    size: int
    note_id: str | None = None
    md5_hash: str
    created_at: datetime

    model_config = {"from_attributes": True, "coerce_numbers_to_str": True}

    @field_validator("id", mode="before")
    @classmethod
    def coerce_id(cls, v: object) -> str:
        return str(v)

    @field_validator("note_id", mode="before")
    @classmethod
    def coerce_note_id(cls, v: object) -> str | None:
        if v is None:
            return None
        return str(v)
