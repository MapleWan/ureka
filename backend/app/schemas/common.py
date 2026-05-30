"""Unified API response schemas."""

from typing import Any, Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """Standard API success response.

    Example:
        {"code": 0, "message": "ok", "data": {...}}
    """

    code: int = 0
    message: str = "ok"
    data: T | None = None


class ErrorResponse(BaseModel):
    """Standard API error response.

    Example:
        {"code": 40001, "message": "Validation error", "data": null}
    """

    code: int
    message: str
    data: None = None


class HealthResponse(BaseModel):
    """Health check response."""

    database: str
    redis: str
    status: str
