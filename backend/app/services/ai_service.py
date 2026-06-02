"""AI Provider 抽象层。

Chat 和 Embedding 独立配置，可分别选择不同厂商。
所有厂商均兼容 OpenAI API 格式，通过 base_url 适配。
"""

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import AsyncGenerator

from openai import AsyncOpenAI

from app.config import settings

logger = logging.getLogger(__name__)


# ── Provider 注册表 ────────────────────────────────────────────────────────


@dataclass
class ProviderConfig:
    """单个 AI Provider 的默认配置。"""

    name: str                # 标识符（如 "zhipu"）
    label: str               # 显示名称（如 "智谱 GLM"）
    base_url: str            # 默认 API 端点
    chat_model: str          # 默认对话模型
    embed_model: str         # 默认 embedding 模型
    embed_dimension: int = 0 # embedding 向量维度（0=未知/自适应）


# 各厂商 OpenAI 兼容端点及默认模型
PROVIDER_REGISTRY: dict[str, ProviderConfig] = {
    "openai": ProviderConfig(
        name="openai", label="OpenAI",
        base_url="https://api.openai.com/v1",
        chat_model="gpt-4o-mini", embed_model="text-embedding-3-small",
        embed_dimension=1536,
    ),
    "ollama": ProviderConfig(
        name="ollama", label="Ollama（本地）",
        base_url="http://localhost:11434/v1",
        chat_model="llama3.1", embed_model="nomic-embed-text",
        embed_dimension=768,
    ),
    "zhipu": ProviderConfig(
        name="zhipu", label="智谱 GLM",
        base_url="https://open.bigmodel.cn/api/paas/v4",
        chat_model="glm-4-flash", embed_model="embedding-3",
        embed_dimension=1024,
    ),
    "kimi": ProviderConfig(
        name="kimi", label="Kimi（月之暗面）",
        base_url="https://api.moonshot.cn/v1",
        chat_model="moonshot-v1-8k", embed_model="moonshot-v1-8k",
        embed_dimension=0,  # 无独立 embedding，不推荐
    ),
    "minimax": ProviderConfig(
        name="minimax", label="MiniMax",
        base_url="https://api.minimax.chat/v1",
        chat_model="abab6.5s-chat", embed_model="embo-01",
        embed_dimension=1536,
    ),
    "deepseek": ProviderConfig(
        name="deepseek", label="DeepSeek",
        base_url="https://api.deepseek.com/v1",
        chat_model="deepseek-chat", embed_model="deepseek-chat",
        embed_dimension=0,  # 无独立 embedding API，不推荐用于向量化
    ),
    "aliyun": ProviderConfig(
        name="aliyun", label="阿里 — 通义千问",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        chat_model="qwen-turbo", embed_model="text-embedding-v3",
        embed_dimension=1024,
    ),
    "tencent": ProviderConfig(
        name="tencent", label="腾讯 — 混元",
        base_url="https://api.hunyuan.cloud.tencent.com/v1",
        chat_model="hunyuan-lite", embed_model="hunyuan-embedding",
        embed_dimension=1024,
    ),
    "bytedance": ProviderConfig(
        name="bytedance", label="火山引擎 — 豆包",
        base_url="https://ark.cn-beijing.volces.com/api/v3",
        chat_model="doubao-lite-128k", embed_model="doubao-embedding",
        embed_dimension=2560,
    ),
    "xiaomi": ProviderConfig(
        name="xiaomi", label="小米 — MiMo",
        base_url="https://api.xiaomimimo.com/v1",
        chat_model="mimo-lite", embed_model="mimo-embedding",
        embed_dimension=0,  # 维度待确认
    ),
}


def get_provider_config(provider_name: str) -> ProviderConfig | None:
    """根据名称获取 provider 配置。"""
    return PROVIDER_REGISTRY.get(provider_name)


def get_available_providers() -> list[dict]:
    """获取所有可用的 provider 列表（供前端下拉选择）。"""
    return [
        {
            "name": p.name, "label": p.label,
            "default_chat_model": p.chat_model,
            "default_embed_model": p.embed_model,
            "embed_dimension": p.embed_dimension,
        }
        for p in PROVIDER_REGISTRY.values()
    ]


def resolve_base_url(provider_name: str, custom_base_url: str = "") -> str:
    """解析最终的 base_url——优先自定义，否则从注册表取。"""
    if custom_base_url:
        return custom_base_url
    cfg = PROVIDER_REGISTRY.get(provider_name)
    if cfg:
        return cfg.base_url
    return settings.AI_BASE_URL


# ── Abstract Provider ───────────────────────────────────────────────────────


class BaseAIProvider(ABC):
    """AI Provider 抽象基类。"""

    @abstractmethod
    async def embed(self, texts: list[str], model: str | None = None) -> list[list[float]]:
        ...

    @abstractmethod
    async def chat(
        self, messages: list[dict], model: str | None = None, stream: bool = False,
    ):
        ...


# ── OpenAI 兼容 Provider ───────────────────────────────────────────────────


class OpenAIProvider(BaseAIProvider):
    """OpenAI 兼容 API Provider。

    通过构造函数注入 provider_name、api_key、base_url 和模型名，
    适配所有 OpenAI 兼容接口的厂商。
    """

    def __init__(
        self,
        *,
        provider_name: str = "openai",
        api_key: str = "",
        base_url: str = "",
        chat_model: str = "",
        embed_model: str = "",
    ) -> None:
        self.provider_name = provider_name
        self._api_key = api_key
        self._base_url = base_url or resolve_base_url(provider_name)
        self._chat_model = chat_model
        self._embed_model = embed_model
        self._client: AsyncOpenAI | None = None

    @property
    def client(self) -> AsyncOpenAI:
        if self._client is None:
            api_key = self._api_key or settings.AI_API_KEY or "not-needed"
            self._client = AsyncOpenAI(api_key=api_key, base_url=self._base_url)
        return self._client

    def _resolve_chat_model(self, model: str | None) -> str:
        if model:
            return model
        if self._chat_model:
            return self._chat_model
        cfg = PROVIDER_REGISTRY.get(self.provider_name)
        if cfg:
            return cfg.chat_model
        return settings.CHAT_MODEL

    def _resolve_embed_model(self, model: str | None) -> str:
        if model:
            return model
        if self._embed_model:
            return self._embed_model
        cfg = PROVIDER_REGISTRY.get(self.provider_name)
        if cfg:
            return cfg.embed_model
        return settings.EMBEDDING_MODEL

    # 单次 embedding API 请求的最大文本数（火山引擎等 provider 限制为 10）
    EMBED_BATCH_SIZE = 10

    async def embed(self, texts: list[str], model: str | None = None) -> list[list[float]]:
        model_name = self._resolve_embed_model(model)

        # 分批调用 embedding API，避免超过单次 batch 大小限制
        all_embeddings: list[list[float]] = []
        for i in range(0, len(texts), self.EMBED_BATCH_SIZE):
            batch = texts[i : i + self.EMBED_BATCH_SIZE]
            try:
                response = await self.client.embeddings.create(
                    model=model_name, input=batch,
                )
                all_embeddings.extend(d.embedding for d in response.data)
            except Exception as e:
                logger.error(
                    "Embedding API 调用失败 (provider=%s, model=%s, batch=%d/%d): %s",
                    self.provider_name, model_name,
                    i // self.EMBED_BATCH_SIZE + 1,
                    (len(texts) + self.EMBED_BATCH_SIZE - 1) // self.EMBED_BATCH_SIZE,
                    e,
                )
                raise

        return all_embeddings

    async def chat(
        self, messages: list[dict], model: str | None = None, stream: bool = False,
    ):
        model_name = self._resolve_chat_model(model)
        try:
            response = await self.client.chat.completions.create(
                model=model_name, messages=messages, stream=stream,
            )
            return response
        except Exception as e:
            logger.error("Chat API 调用失败 (provider=%s, model=%s): %s",
                         self.provider_name, model_name, e)
            raise


# ── Provider 工厂 — Chat / Embed 独立 ────────────────────────────────────


_chat_provider: OpenAIProvider | None = None
_embed_provider: OpenAIProvider | None = None
_chat_provider_key: str = ""
_embed_provider_key: str = ""


def _make_cache_key(provider_name: str, api_key: str, base_url: str, model: str) -> str:
    return f"{provider_name}|{api_key[:8]}|{base_url}|{model}"


def get_chat_provider(
    provider_name: str = "",
    api_key: str = "",
    base_url: str = "",
    model: str = "",
) -> OpenAIProvider:
    """获取对话 Provider 实例（带缓存）。

    优先使用用户偏好配置，fallback 到全局 settings。
    """
    global _chat_provider, _chat_provider_key

    name = provider_name or settings.AI_PROVIDER
    key = _make_cache_key(name, api_key, base_url, model)

    if _chat_provider is not None and _chat_provider_key == key:
        return _chat_provider

    effective_key = api_key or settings.AI_API_KEY
    _chat_provider = OpenAIProvider(
        provider_name=name,
        api_key=effective_key if effective_key else "",
        base_url=base_url,
        chat_model=model,
    )
    _chat_provider_key = key
    logger.info("Chat Provider 初始化: %s (base_url=%s)", name, _chat_provider._base_url)
    return _chat_provider


def get_embed_provider(
    provider_name: str = "",
    api_key: str = "",
    base_url: str = "",
    model: str = "",
) -> OpenAIProvider:
    """获取 Embedding Provider 实例（带缓存）。

    优先使用用户偏好配置，fallback 到全局 settings。
    """
    global _embed_provider, _embed_provider_key

    name = provider_name or settings.AI_PROVIDER
    key = _make_cache_key(name, api_key, base_url, model)

    if _embed_provider is not None and _embed_provider_key == key:
        return _embed_provider

    effective_key = api_key or settings.AI_API_KEY
    _embed_provider = OpenAIProvider(
        provider_name=name,
        api_key=effective_key if effective_key else "",
        base_url=base_url,
        embed_model=model,
    )
    _embed_provider_key = key
    logger.info("Embed Provider 初始化: %s (base_url=%s)", name, _embed_provider._base_url)
    return _embed_provider


# 兼容旧接口
def get_ai_provider() -> OpenAIProvider:
    """获取 AI Provider（兼容旧调用，使用全局配置）。"""
    return get_chat_provider()


def reset_ai_provider() -> None:
    """重置所有 AI Provider 缓存。"""
    global _chat_provider, _embed_provider, _chat_provider_key, _embed_provider_key
    _chat_provider = None
    _embed_provider = None
    _chat_provider_key = ""
    _embed_provider_key = ""
    logger.info("AI Provider 已重置")
