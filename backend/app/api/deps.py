"""FastAPI dependency injection functions."""

import hashlib
from typing import AsyncGenerator

from fastapi import Depends, HTTPException, Request
from jose import JWTError
from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import async_session_factory
from app.models.api_key import ApiKey
from app.models.user import User
from app.services.auth_service import (
    decode_token,
    get_user_by_id,
    is_blacklisted,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency that provides an async database session per request."""
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def get_redis() -> AsyncGenerator[Redis, None]:
    """Dependency that provides a Redis connection."""
    client = Redis.from_url(settings.REDIS_URL)
    try:
        yield client
    finally:
        await client.aclose()


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
) -> User:
    """Unified authentication dependency.

    Priority: API Key (uk_ prefix) → JWT (default Bearer token).
    """
    auth_header = request.headers.get("Authorization", "")

    if not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail={"code": 40104, "message": "Not authenticated", "data": None},
        )

    token = auth_header.removeprefix("Bearer ")

    # ── API Key Auth (uk_ prefix) ──────────────────────────────────────
    if token.startswith("uk_"):
        # Extract prefix for DB lookup
        prefix = token[:11]  # uk_ + 8 chars
        key_hash = hashlib.sha256(token.encode()).hexdigest()

        result = await db.execute(
            select(ApiKey).where(
                ApiKey.prefix == prefix,
                ApiKey.is_active == True,
            )
        )
        api_key = result.scalar_one_or_none()

        if not api_key or api_key.key_hash != key_hash:
            raise HTTPException(
                status_code=401,
                detail={"code": 40101, "message": "Invalid API key", "data": None},
            )

        # Check expiration
        from datetime import datetime, timezone

        if api_key.expires_at and api_key.expires_at < datetime.now(timezone.utc):
            raise HTTPException(
                status_code=401,
                detail={"code": 40103, "message": "API key expired", "data": None},
            )

        # Update last_used_at
        api_key.last_used_at = datetime.now(timezone.utc)
        await db.commit()

        return await get_user_by_id(db, str(api_key.user_id))

    # ── JWT Auth ───────────────────────────────────────────────────────
    try:
        payload = decode_token(token)
    except JWTError:
        raise HTTPException(
            status_code=401,
            detail={"code": 40106, "message": "Access token expired", "data": None},
        )

    # Only access tokens can access API
    if payload.get("type") != "access":
        raise HTTPException(
            status_code=401,
            detail={"code": 40104, "message": "Not authenticated", "data": None},
        )

    # Check blacklist
    jti = payload.get("jti")
    if jti and await is_blacklisted(redis, jti):
        raise HTTPException(
            status_code=401,
            detail={"code": 40105, "message": "Token has been revoked", "data": None},
        )

    user = await get_user_by_id(db, payload["sub"])
    if not user or not user.is_active:
        raise HTTPException(
            status_code=403,
            detail={"code": 40301, "message": "Account is disabled", "data": None},
        )

    return user
