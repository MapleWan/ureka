"""API Key request/response schemas."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator


def _coerce_id(v: object) -> str:
    return str(v)


class ApiKeyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    expires_in_days: int | None = None


class ApiKeyCreateResponse(BaseModel):
    id: str
    name: str
    prefix: str
    full_key: str
    created_at: datetime
    expires_at: datetime | None = None

    model_config = {"from_attributes": True}

    @field_validator("id", mode="before")
    @classmethod
    def coerce_id(cls, v: object) -> str:
        return str(v)


class ApiKeyListItem(BaseModel):
    id: str
    name: str
    prefix: str
    is_active: bool
    last_used_at: datetime | None = None
    expires_at: datetime | None = None
    created_at: datetime

    model_config = {"from_attributes": True}

    @field_validator("id", mode="before")
    @classmethod
    def coerce_id(cls, v: object) -> str:
        return str(v)
