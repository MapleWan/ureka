"""API Key management service."""

import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.api_key import ApiKey


def generate_api_key() -> tuple[str, str, str]:
    """Generate a new API key.

    Returns (full_key, prefix, key_hash).
    - full_key: uk_<8-char prefix><64-char secret>  (return to user ONCE)
    - prefix: uk_<8-char prefix>  (store in DB for lookup)
    - key_hash: SHA-256(full_key)  (store in DB, never return)
    """
    prefix_chars = secrets.token_hex(4)  # 8 hex chars
    secret = secrets.token_urlsafe(48)  # ~64 base64 chars
    prefix = f"uk_{prefix_chars}"
    full_key = f"{prefix}{secret}"
    key_hash = hashlib.sha256(full_key.encode()).hexdigest()
    return full_key, prefix, key_hash


async def create_api_key(
    db: AsyncSession,
    user_id: uuid.UUID,
    name: str,
    expires_in_days: int | None = None,
) -> tuple[ApiKey, str]:
    """Create a new API key for a user. Returns (api_key_record, full_key)."""
    full_key, prefix, key_hash = generate_api_key()

    expires_at = None
    if expires_in_days:
        expires_at = datetime.now(timezone.utc) + timedelta(days=expires_in_days)

    api_key = ApiKey(
        user_id=user_id,
        name=name,
        prefix=prefix,
        key_hash=key_hash,
        expires_at=expires_at,
    )
    db.add(api_key)
    await db.commit()
    await db.refresh(api_key)

    return api_key, full_key


async def list_api_keys(db: AsyncSession, user_id: uuid.UUID) -> list[ApiKey]:
    result = await db.execute(
        select(ApiKey)
        .where(ApiKey.user_id == user_id)
        .order_by(ApiKey.created_at.desc())
    )
    return list(result.scalars().all())


async def revoke_api_key(db: AsyncSession, api_key_id: uuid.UUID, user_id: uuid.UUID) -> bool:
    """Revoke an API key. Returns True if successful, False if not found."""
    result = await db.execute(
        select(ApiKey).where(ApiKey.id == api_key_id, ApiKey.user_id == user_id)
    )
    api_key = result.scalar_one_or_none()
    if not api_key:
        return False
    api_key.is_active = False
    await db.commit()
    return True
