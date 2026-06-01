"""AI 配置 API 端点 — Provider 列表查询。"""

from fastapi import APIRouter

from app.services.ai_service import get_available_providers

router = APIRouter(prefix="/ai", tags=["ai"])


@router.get("/providers")
async def list_providers():
    """获取所有可用的 AI Provider 列表。

    返回每个 provider 的名称、显示标签和默认对话模型，
    供前端设置页面渲染 provider 下拉选择器。
    """
    providers = get_available_providers()

    return {
        "code": 0,
        "message": "ok",
        "data": {"providers": providers},
    }
