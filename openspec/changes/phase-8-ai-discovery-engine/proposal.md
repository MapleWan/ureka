## Why

ureka 作为"发现式个人知识库"，其核心差异化价值在于 AI 驱动的知识再发现与关联——用户存入笔记后，系统应主动帮助用户"重新遇见"遗忘的知识、发现笔记间的隐藏关联，并通过自然语言对话检索知识库。当前 MVP（Phase 1-7）已完成笔记 CRUD、标签分类、全文搜索等基础功能，但缺少 AI 层的核心能力，这正是 ureka 区别于普通笔记应用的灵魂所在。

## What Changes

- **新增 Embedding Pipeline**：为每条笔记自动生成向量嵌入（embedding），存储到 pgvector，支持后续语义检索和发现功能
- **新增语义搜索**：在现有全文搜索基础上增加向量语义搜索，并通过混合融合排序提升搜索质量
- **新增发现引擎**：实现四种发现模式——今日重发现（时间衰减+加权推荐）、灵感共振（语义相似笔记推荐）、随机邂逅（加权随机）、多信号融合排序（向量+标签+链接拓扑）
- **新增 RAG 对话**：基于知识库的检索增强生成对话，支持 WebSocket 流式输出和笔记引用
- **新增前端 DiscoveryWall 页面**：发现页三区域布局（重发现卡片、灵感瀑布流、随机邂逅卡片）
- **新增前端 Chat UI**：双栏对话界面，支持流式输出动画和笔记引用跳转
- **新增前端知识图谱页**：D3.js 力导向图展示笔记关联网络，支持交互式浏览
- **新增 CLI AI 命令**：`ureka discover`、`ureka rediscover`、`ureka ask` 三个 AI 相关命令
- **新增 AI 配置管理**：支持 OpenAI / Ollama 双 Provider 切换，用户偏好中可动态选择模型

## Capabilities

### New Capabilities

- `embedding-pipeline`: 笔记向量嵌入生成与管理——pgvector 存储、异步生成 Pipeline、AI Provider 封装（OpenAI + Ollama）、文本分块策略
- `semantic-search`: 语义搜索——query 向量化、cosine 相似度检索、与全文搜索的混合融合排序（RRF/加权）
- `discovery-engine`: 发现引擎——今日重发现（时间衰减+混合加权）、灵感共振（语义相似推荐）、随机邂逅（加权随机）、多信号融合排序（向量+标签 Jaccard+链接 BFS）
- `rag-chat`: RAG 对话——ChatSession/ChatMessage 数据模型、RAG Pipeline（检索→拼接上下文→LLM 生成）、WebSocket 流式对话、会话管理、AI 自动命名
- `discovery-wall-ui`: 前端发现页——DiscoveryWall 三区域布局、重发现卡片、灵感 Masonry 瀑布流、随机邂逅卡片
- `chat-ui`: 前端对话界面——双栏布局、消息气泡（用户/AI）、流式输出动画、笔记引用跳转、历史懒加载
- `knowledge-graph-ui`: 前端知识图谱——D3.js 力导向图、节点交互（拖拽/缩放/悬停/点击）、推荐关联虚线、图例工具栏
- `cli-ai-commands`: CLI AI 命令——`ureka discover`、`ureka rediscover`、`ureka ask`（流式输出）

### Modified Capabilities

- `search-api`: 搜索 API 扩展——新增 POST /api/v1/search/semantic 端点和混合搜索模式，现有全文搜索接口保持不变

## Impact

- **后端新增**：`ai_service.py`、`discovery_service.py`、`chat_service.py`、`embedding_service.py` 四个新 Service；`note_embedding.py`、`chat_session.py`、`chat_message.py` 三个新 Model；`/api/v1/search/semantic`、`/api/v1/discovery/*`、`/api/v1/chat/*` 新路由
- **后端修改**：`note_service.py` 需在笔记创建/更新后触发异步 embedding 任务；`search_service.py` 需扩展语义搜索和混合搜索方法；`config.py` 已有 AI 配置项但需验证完整
- **数据库新增**：`note_embeddings` 表（pgvector vector(1536) + IVFFlat 索引）、`chat_sessions` 表、`chat_messages` 表
- **前端新增**：`DiscoveryWallView`、`ChatView`、`GraphView` 三个新页面；`discovery.ts`、`chat.ts`、`graph.ts` 三个新 Store；DiscoveryCard、ChatBubble、GraphCanvas 等新组件
- **CLI 新增**：`discover`、`rediscover`、`ask` 三个新命令
- **依赖新增**：pgvector 扩展（已就绪）、openai Python SDK、D3.js / vis-network 前端库
- **不涉及破坏性变更**：所有现有 API 和功能保持不变
