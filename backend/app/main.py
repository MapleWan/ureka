"""ureka FastAPI application entry point."""

import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from redis.asyncio import Redis
from sqlalchemy import text
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api.v1.router import api_v1_router
from app.config import settings
from app.core.exceptions import (
    AppException,
    app_exception_handler,
    general_exception_handler,
    http_exception_handler,
    validation_exception_handler,
)
from app.core.logging import setup_logging
from app.database import async_session_factory
from app.schemas.common import ApiResponse, HealthResponse
from app.services import attachment_service
from app.services.file_storage import (
    _get_attachment_path,
    init_attachments_storage,
    init_notes_storage,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifecycle."""
    setup_logging()
    init_notes_storage()
    init_attachments_storage()
    yield


app = FastAPI(
    title="ureka API",
    description="发现式个人知识库系统 API",
    version="0.1.0",
    docs_url="/docs",
    lifespan=lifespan,
)

# ── Middleware ────────────────────────────────────────────────────────────

origins = [origin.strip() for origin in settings.CORS_ORIGINS.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Exception Handlers ────────────────────────────────────────────────────

app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# ── Routers ───────────────────────────────────────────────────────────────

app.include_router(api_v1_router)


# ── Public Static Files（无需认证的静态资源直链）──────────────────────────


@app.get("/files/{attachment_id}/{filename}")
async def serve_attachment_file(attachment_id: str, filename: str):
    """公开的附件静态资源直链.

    通过 UUID 作为资源标识，无需认证即可访问。
    适用于 Markdown 中的图片嵌入和文件链接。
    """
    try:
        aid = uuid.UUID(attachment_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="无效的附件 ID")

    async with async_session_factory() as db:
        try:
            attachment = await attachment_service.get_attachment_public(db, aid)
        finally:
            await db.close()

    if not attachment:
        raise HTTPException(status_code=404, detail="附件不存在")

    # 验证 filename 匹配（防止 URL 篡改）
    if attachment.original_name != filename:
        raise HTTPException(status_code=404, detail="文件名不匹配")

    file_path = str(_get_attachment_path(attachment.user_id, attachment.filename))
    if not file_path:
        raise HTTPException(status_code=404, detail="文件不存在")

    # 图片 inline 显示，其他文件 attachment 下载
    is_image = (attachment.mime_type or "").startswith("image/")
    return FileResponse(
        path=file_path,
        media_type=attachment.mime_type or "application/octet-stream",
        filename=attachment.original_name,
        content_disposition_type="inline" if is_image else "attachment",
    )


# ── Root / Health ─────────────────────────────────────────────────────────


@app.get("/")
async def root():
    """Root endpoint returning service status."""
    return ApiResponse(data={"status": "ok"}).model_dump()


@app.get("/health")
async def health_check():
    """Health check endpoint — verifies database and redis connectivity."""
    # Check PostgreSQL
    try:
        async with async_session_factory() as session:
            await session.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:
        db_status = "unavailable"

    # Check Redis
    try:
        redis = Redis.from_url(settings.REDIS_URL)
        await redis.ping()
        await redis.aclose()
        redis_status = "ok"
    except Exception:
        redis_status = "unavailable"

    # Determine overall status
    is_healthy = db_status == "ok" and redis_status == "ok"
    status_code = 200 if is_healthy else 503

    return HealthResponse(
        database=db_status,
        redis=redis_status,
        status="healthy" if is_healthy else "unhealthy",
    ).model_dump()
