"""User and auth request/response schemas."""

import re
from datetime import datetime

from pydantic import BaseModel, Field, field_validator


EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")


def validate_email(v: str) -> str:
    if not EMAIL_PATTERN.match(v):
        raise ValueError("Invalid email format")
    return v


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def email_valid(cls, v: str) -> str:
        return validate_email(v)


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True, "coerce_numbers_to_str": True}

    @field_validator("id", mode="before")
    @classmethod
    def coerce_id(cls, v: object) -> str:
        return str(v)


class UserUpdate(BaseModel):
    username: str | None = Field(default=None, min_length=3, max_length=50)
    email: str | None = Field(default=None, min_length=5, max_length=255)
    current_password: str | None = None  # Required when changing email

    @field_validator("email")
    @classmethod
    def email_valid(cls, v: str | None) -> str | None:
        if v is not None:
            return validate_email(v)
        return v


class PreferenceResponse(BaseModel):
    theme: str = "auto"
    language: str = "zh-CN"
    # Chat 配置
    chat_provider: str = "openai"
    chat_api_key: str = ""
    chat_base_url: str = ""
    chat_model: str = ""
    # Embedding 配置
    embed_provider: str = "openai"
    embed_api_key: str = ""
    embed_base_url: str = ""
    embed_model: str = ""
    # 其他
    daily_discovery_enabled: bool = True

    model_config = {"from_attributes": True}


class PreferenceUpdate(BaseModel):
    theme: str | None = None
    language: str | None = None
    # Chat 配置
    chat_provider: str | None = None
    chat_api_key: str | None = None
    chat_base_url: str | None = None
    chat_model: str | None = None
    # Embedding 配置
    embed_provider: str | None = None
    embed_api_key: str | None = None
    embed_base_url: str | None = None
    embed_model: str | None = None
    # 其他
    daily_discovery_enabled: bool | None = None
