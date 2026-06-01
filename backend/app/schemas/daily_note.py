"""Daily note request/response schemas."""

from datetime import date, datetime

from pydantic import BaseModel, Field, field_validator


class DailyNoteCreate(BaseModel):
    """Request schema for creating a daily note."""

    content: str = Field(default="")
    mood: str | None = Field(default=None, max_length=50)


class DailyNoteUpdate(BaseModel):
    """Request schema for updating a daily note (partial update)."""

    content: str | None = Field(default=None)
    mood: str | None = Field(default=None, max_length=50)


class DailyNoteResponse(BaseModel):
    """Response schema for a daily note."""

    id: str
    date: date
    content: str
    mood: str | None = None
    ai_summary: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True, "coerce_numbers_to_str": True}

    @field_validator("id", mode="before")
    @classmethod
    def coerce_id(cls, v: object) -> str:
        return str(v)


class CalendarResponse(BaseModel):
    """Response schema for monthly calendar dates."""

    dates: list[str] = []
