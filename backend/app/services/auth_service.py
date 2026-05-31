"""Authentication service — password hashing, JWT, token blacklist."""

import uuid
from datetime import datetime, timedelta, timezone

import bcrypt
from jose import JWTError, jwt
from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.user import User


# ── Password ────────────────────────────────────────────────────────────────


def hash_password(password: str) -> str:
    # Truncate to 72 bytes (bcrypt limit)
    password_bytes = password.encode("utf-8")[:72]
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password_bytes, salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    password_bytes = plain_password.encode("utf-8")[:72]
    return bcrypt.checkpw(password_bytes, hashed_password.encode("utf-8"))


# ── JWT ─────────────────────────────────────────────────────────────────────


def create_access_token(user_id: str) -> tuple[str, str, datetime]:
    """Create an access token (15min). Returns (token, jti, expires_at)."""
    jti = uuid.uuid4().hex
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {
        "sub": user_id,
        "jti": jti,
        "exp": expires_at,
        "iat": datetime.now(timezone.utc),
        "type": "access",
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")
    return token, jti, expires_at


def create_refresh_token(user_id: str) -> tuple[str, str, datetime]:
    """Create a refresh token (7d). Returns (token, jti, expires_at)."""
    jti = uuid.uuid4().hex
    expires_at = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    payload = {
        "sub": user_id,
        "jti": jti,
        "exp": expires_at,
        "iat": datetime.now(timezone.utc),
        "type": "refresh",
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")
    return token, jti, expires_at


def decode_token(token: str) -> dict:
    """Decode and verify a JWT token. Raises JWTError if invalid."""
    return jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])


# ── Blacklist ───────────────────────────────────────────────────────────────


async def add_to_blacklist(redis: Redis, jti: str, expires_at: datetime) -> None:
    """Add a token JTI to the Redis blacklist with TTL."""
    now = datetime.now(timezone.utc)
    ttl = max(1, int((expires_at - now).total_seconds()))
    await redis.setex(f"bl:{jti}", ttl, "revoked")


async def is_blacklisted(redis: Redis, jti: str) -> bool:
    """Check if a token JTI is in the blacklist. Returns False if Redis unavailable."""
    try:
        return await redis.exists(f"bl:{jti}") > 0
    except Exception:
        return False


# ── User Lookup ─────────────────────────────────────────────────────────────


async def get_user_by_id(db: AsyncSession, user_id: str) -> User | None:
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def get_user_by_username(db: AsyncSession, username: str) -> User | None:
    result = await db.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()
