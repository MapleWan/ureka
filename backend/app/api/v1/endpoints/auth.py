"""Auth endpoints — register, login, refresh, logout."""

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_redis
from app.config import settings
from app.models.user import User
from app.schemas.user import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.services.auth_service import (
    add_to_blacklist,
    create_access_token,
    create_refresh_token,
    decode_token,
    get_user_by_email,
    get_user_by_username,
    hash_password,
    is_blacklisted,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """Register a new user account."""
    if await get_user_by_username(db, body.username):
        raise HTTPException(
            status_code=409,
            detail={"code": 40901, "message": "Username already taken", "data": None},
        )
    if await get_user_by_email(db, body.email):
        raise HTTPException(
            status_code=409,
            detail={"code": 40902, "message": "Email already registered", "data": None},
        )

    user = User(
        username=body.username,
        email=body.email,
        password_hash=hash_password(body.password),
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    return {
        "code": 0,
        "message": "ok",
        "data": UserResponse.model_validate(user).model_dump(mode="json"),
    }


@router.post("/login")
async def login(
    body: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """Login with email + password. Returns access_token, sets refresh_token cookie."""
    user = await get_user_by_email(db, body.email)
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail={"code": 40101, "message": "Invalid email or password", "data": None},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail={"code": 40301, "message": "Account is disabled", "data": None},
        )

    access_token, _, _ = create_access_token(str(user.id))
    refresh_token, _, refresh_exp = create_refresh_token(str(user.id))

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=True,
        samesite="lax",
        path="/api/v1/auth",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
    )

    return {
        "code": 0,
        "message": "ok",
        "data": TokenResponse(access_token=access_token).model_dump(),
    }


@router.post("/refresh")
async def refresh(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    """Refresh access_token using refresh_token from httpOnly cookie."""
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        raise HTTPException(
            status_code=401,
            detail={"code": 40104, "message": "Not authenticated", "data": None},
        )

    try:
        payload = decode_token(refresh_token)
    except Exception:
        response.delete_cookie("refresh_token", path="/api/v1/auth")
        raise HTTPException(
            status_code=401,
            detail={"code": 40102, "message": "Refresh token expired", "data": None},
        )

    if payload.get("type") != "refresh":
        raise HTTPException(
            status_code=401,
            detail={"code": 40104, "message": "Not authenticated", "data": None},
        )

    # Check blacklist
    jti = payload.get("jti")
    if jti and await is_blacklisted(redis, jti):
        response.delete_cookie("refresh_token", path="/api/v1/auth")
        raise HTTPException(
            status_code=401,
            detail={"code": 40105, "message": "Token has been revoked", "data": None},
        )

    # Issue new tokens
    user_id = payload["sub"]
    access_token, _, _ = create_access_token(user_id)
    new_refresh_token, _, new_refresh_exp = create_refresh_token(user_id)

    # Blacklist old refresh token
    from datetime import datetime, timezone

    old_exp = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
    await add_to_blacklist(redis, jti, old_exp)

    # Set new refresh cookie
    response.set_cookie(
        key="refresh_token",
        value=new_refresh_token,
        httponly=True,
        secure=True,
        samesite="lax",
        path="/api/v1/auth",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
    )

    return {
        "code": 0,
        "message": "ok",
        "data": TokenResponse(access_token=access_token).model_dump(),
    }


@router.delete("/logout")
async def logout(
    request: Request,
    response: Response,
    redis: Redis = Depends(get_redis),
):
    """Logout — blacklist tokens and clear cookie."""
    # Blacklist access token
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer ") and not auth_header.removeprefix("Bearer ").startswith("uk_"):
        try:
            token = auth_header.removeprefix("Bearer ")
            payload = decode_token(token)
            from datetime import datetime, timezone

            exp = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
            await add_to_blacklist(redis, payload["jti"], exp)
        except Exception:
            pass  # Token already invalid, no need to blacklist

    # Blacklist refresh token
    refresh_token = request.cookies.get("refresh_token")
    if refresh_token:
        try:
            payload = decode_token(refresh_token)
            from datetime import datetime, timezone

            exp = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
            await add_to_blacklist(redis, payload["jti"], exp)
        except Exception:
            pass

    response.delete_cookie("refresh_token", path="/api/v1/auth")
    return {"code": 0, "message": "ok", "data": None}
