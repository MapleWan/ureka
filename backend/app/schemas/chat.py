"""Chat 对话相关 Pydantic schema。"""

from datetime import datetime

from pydantic import BaseModel, Field


class ChatSessionCreate(BaseModel):
    """创建对话会话请求。"""

    title: str = Field(default="新对话", max_length=200)


class ChatSessionResponse(BaseModel):
    """对话会话响应。"""

    id: str
    title: str
    model: str
    message_count: int = 0
    updated_at: datetime

    model_config = {"from_attributes": True, "coerce_numbers_to_str": True}


class ChatSessionDetailResponse(BaseModel):
    """对话会话详情响应。"""

    id: str
    title: str
    model: str
    message_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True, "coerce_numbers_to_str": True}


class ChatMessageResponse(BaseModel):
    """对话消息响应。"""

    id: str
    session_id: str
    role: str
    content: str
    references: dict | list | None = None
    token_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True, "coerce_numbers_to_str": True}


class ChatMessageListResponse(BaseModel):
    """对话消息分页响应。"""

    items: list[ChatMessageResponse]
    total: int
    page: int
    page_size: int


class ChatSendRequest(BaseModel):
    """发送消息请求。"""

    content: str = Field(..., min_length=1, max_length=10000, description="用户消息内容")
