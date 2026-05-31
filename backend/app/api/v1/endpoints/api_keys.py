"""API Key management endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.api_key import ApiKeyCreate, ApiKeyCreateResponse, ApiKeyListItem
from app.services.api_key_service import create_api_key, list_api_keys, revoke_api_key

router = APIRouter(tags=["api-keys"])


@router.get("/users/me/api-keys")
async def get_api_keys(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all API keys for the current user."""
    keys = await list_api_keys(db, current_user.id)
    return {
        "code": 0,
        "message": "ok",
        "data": [
            ApiKeyListItem.model_validate(k).model_dump(mode="json") for k in keys
        ],
    }


@router.post("/users/me/api-keys", status_code=201)
async def create_api_key_endpoint(
    body: ApiKeyCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new API key. The full key is returned ONLY in this response."""
    api_key, full_key = await create_api_key(
        db, current_user.id, body.name, body.expires_in_days
    )
    return {
        "code": 0,
        "message": "ok",
        "data": {
            "id": str(api_key.id),
            "name": api_key.name,
            "prefix": api_key.prefix,
            "full_key": full_key,
            "created_at": api_key.created_at.isoformat(),
            "expires_at": api_key.expires_at.isoformat() if api_key.expires_at else None,
        },
    }


@router.delete("/users/me/api-keys/{key_id}")
async def delete_api_key(
    key_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Revoke an API key — sets is_active=False, immediate effect."""
    success = await revoke_api_key(db, key_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=404,
            detail={"code": 40401, "message": "API key not found", "data": None},
        )
    return {"code": 0, "message": "ok", "data": None}
