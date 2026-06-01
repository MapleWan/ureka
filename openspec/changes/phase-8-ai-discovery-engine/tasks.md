## 1. Embedding Pipeline — 数据模型与基础设施

- [x] 1.1 创建 NoteEmbedding SQLAlchemy Model（backend/app/models/note_embedding.py），字段：id、note_id（FK → notes.id CASCADE）、chunk_index、embedding（pgvector vector）、model、token_count、created_at
- [x] 1.2 编写 Alembic 迁移文件：创建 note_embeddings 表 + IVFFlat 索引（确保 pgvector 扩展已启用）
- [x] 1.3 创建 NoteEmbedding Pydantic Schema（backend/app/schemas/embedding.py）

## 2. Embedding Pipeline — AI Provider 与生成服务

- [x] 2.1 实现 AI Provider 抽象层（backend/app/services/ai_service.py）：BaseAIProvider 抽象基类（embed/chat 方法）、OpenAIProvider（兼容 OpenAI + Ollama API 格式）、provider 工厂函数（根据 AI_PROVIDER 配置实例化）
- [x] 2.2 实现文本分块服务（embedding_service.py 内）：按 Markdown 段落/标题边界分块，chunk_size=512 tokens，overlap=50 tokens，代码块不截断
- [x] 2.3 实现 Embedding 生成服务（backend/app/services/embedding_service.py）：调用 AIProvider.embed() → 批量写入 note_embeddings 表
- [x] 2.4 实现异步 Embedding Pipeline：FastAPI BackgroundTasks 在笔记创建/更新后触发；查询笔记时 lazy 补偿缺失的 embedding
- [x] 2.5 修改 note_service.py：在 create_note 和 update_note 方法末尾注入 embedding 后台任务触发逻辑
- [x] 2.6 实现 Embedding 全量重建功能（供切换模型后使用）——遍历所有笔记重新生成 embedding

## 3. 语义搜索 — 后端 API

- [x] 3.1 在 search_service.py 中实现 semantic_search() 方法：query → embedding → pgvector cosine 相似度检索（`<=>` 操作符）→ Top-K 返回
- [x] 3.2 在 search_service.py 中实现 hybrid_search() 方法：并行执行全文搜索 + 语义搜索 → RRF 融合排序（k=60）
- [x] 3.3 扩展 search_service.py 统一入口：search(query, type, user_id) 根据 type 参数（fulltext/semantic/hybrid）路由
- [x] 3.4 创建 POST /api/v1/search/semantic 端点（backend/app/api/v1/endpoints/search.py 中新增）
- [x] 3.5 创建 POST /api/v1/search/hybrid 端点
- [x] 3.6 修改 GET /api/v1/search 端点：type 参数支持 `semantic` 和 `hybrid`，转发到对应方法

## 4. 发现引擎 — 后端 API

- [x] 4.1 创建 discovery_service.py（backend/app/services/discovery_service.py）：实现时间衰减算法（decay_score = base_score × e^(-λ × days)，λ 可配置）、Jaccard 标签共现计算、BFS 链接拓扑距离计算
- [x] 4.2 实现多信号融合排序方法（score = α·cosine_sim + β·jaccard_tag + γ·(1/(1+bfs_distance))，α=0.5/β=0.3/γ=0.2）
- [x] 4.3 实现 GET /api/v1/discovery/rediscover 端点：返回 3-5 篇时间衰减+混合加权推荐笔记
- [x] 4.4 实现 GET /api/v1/discovery/resonate 端点：查询笔记语义相似 Top-K（过滤 3 个月内笔记）
- [x] 4.5 实现 GET /api/v1/discovery/random 端点：加权随机邂逅，支持 count 参数（1-5），Redis 记录近期返回笔记避免重复
- [x] 4.6 注册 discovery 路由到 /api/v1/ 路由模块

## 5. RAG 对话 — 数据模型与服务

- [x] 5.1 创建 ChatSession SQLAlchemy Model（backend/app/models/chat_session.py）：id、user_id（FK）、title、model、created_at、updated_at
- [x] 5.2 创建 ChatMessage SQLAlchemy Model（backend/app/models/chat_message.py）：id、session_id（FK CASCADE）、role（枚举 user/assistant/system）、content、references（JSONB）、token_count、created_at
- [x] 5.3 编写 Alembic 迁移文件：创建 chat_sessions + chat_messages 表
- [x] 5.4 创建 Chat Pydantic Schema（backend/app/schemas/chat.py）：ChatSessionCreate、ChatSessionResponse、ChatMessageResponse、ChatSendRequest
- [x] 5.5 实现 chat_service.py（backend/app/services/chat_service.py）：session CRUD、RAG Pipeline（query→embedding→pgvector Top-K→拼接 System Prompt→LLM 生成）、消息存储、AI 自动会话命名

## 6. RAG 对话 — API 端点

- [x] 6.1 实现 POST /api/v1/chat/sessions 创建会话端点
- [x] 6.2 实现 GET /api/v1/chat/sessions 会话列表端点
- [x] 6.3 实现 GET /api/v1/chat/sessions/{id} 会话详情端点
- [x] 6.4 实现 DELETE /api/v1/chat/sessions/{id} 删除会话端点
- [x] 6.5 实现 WS /api/v1/chat/sessions/{id}/stream WebSocket 流式对话端点：token 查询参数认证、JSON 消息协议（type: token/done/error）、逐 token 推送 LLM 输出
- [x] 6.6 实现 GET /api/v1/chat/sessions/{id}/messages 历史消息分页端点
- [x] 6.7 注册 chat 路由到 /api/v1/ 路由模块

## 7. 知识图谱 — 后端 API

- [x] 7.1 实现 GET /api/v1/graph 端点：返回当前用户所有笔记的 nodes 数组（note_id、title、is_archived、degree、tags）和 edges 数组（source、target、type[explicit/semantic]、weight）
- [x] 7.2 在 graph 数据构建中：解析 Markdown `[[链接]]` 生成 explicit 边、基于 cosine 相似度（> 0.5 阈值）生成 semantic 边
- [x] 7.3 注册 graph 路由到 /api/v1/ 路由模块

## 8. AI 配置管理

- [x] 8.1 更新 config.py：完善 AI 配置项（确认 AI_PROVIDER、AI_API_KEY、AI_BASE_URL、EMBEDDING_MODEL、CHAT_MODEL 完整可用，添加 DISCOVERY_DECAY_LAMBDA、DISCOVERY_FUSION_WEIGHTS 等可调参数）
- [x] 8.2 实现 GET/PUT /api/v1/users/me/preferences 端点：支持读写用户 AI 偏好（provider、model），用户偏好覆盖全局配置
- [x] 8.3 安装后端 Python 依赖：openai SDK（pip install openai）

## 9. 前端 — DiscoveryWall 发现页

- [x] 9.1 创建 DiscoveryWallView 页面组件（frontend/src/views/discovery/DiscoveryWallView.vue）：三区域布局（标题区+重发现+瀑布流+邂逅）
- [x] 9.2 创建 RediscoverCard 组件：左侧 amber 强调条、遗忘天数、标签 pills
- [x] 9.3 创建 ResonateMasonry 瀑布流组件：CSS columns / Masonry.js 3 列不等高布局、响应式列数
- [x] 9.4 创建 RandomEncounterCard 组件：amber 边框、大号引用文字、"再来一页"按钮
- [x] 9.5 创建 discovery Pinia Store（frontend/src/stores/discovery.ts）：rediscoverItems、resonateItems、randomEncounter 状态及加载方法
- [x] 9.6 注册 /discovery 路由

## 10. 前端 — Chat UI 对话界面

- [x] 10.1 创建 ChatView 页面（frontend/src/views/chat/ChatView.vue）：双栏布局（左侧会话列表 260px + 右侧聊天区）
- [x] 10.2 创建 SessionList 组件：对话列表项（标题、预览、时间）、新建对话按钮、响应式移动端切换
- [x] 10.3 创建 ChatBubble 组件：用户消息右对齐、AI 消息左对齐含头像、Markdown 渲染、引用 pill badge 可点击跳转
- [x] 10.4 创建 StreamingAnimation 组件：amber 脉冲点动画（首 token 前）、逐 token 追加（首 token 后）、闪烁光标
- [x] 10.5 创建 MessageInput 组件：多行输入（最多 5 行）、Enter 发送 / Shift+Enter 换行、发送中禁用
- [x] 10.6 创建 chat Pinia Store（frontend/src/stores/chat.ts）：sessions、currentSessionId、messages、isStreaming、WebSocket 连接管理（connect/disconnect/reconnect）
- [x] 10.7 实现对话历史懒加载（滚动到顶部加载更早消息）+ 新消息自动滚动
- [x] 10.8 注册 /chat 路由

## 11. 前端 — 知识图谱页面

- [x] 11.1 创建 GraphView 页面（frontend/src/views/graph/GraphView.vue）：D3.js 力导向图画布 + 工具栏 + 图例
- [x] 11.2 实现 D3.js force simulation：节点（圆形、大小反映关联度、颜色区分活跃/归档）、连线（实线=显式链接、虚线=AI 推荐关联）
- [x] 11.3 实现图谱交互：缩放（滚轮）、平移（拖拽空白）、节点拖拽、悬停 tooltip（显示标题+摘要）、点击跳转笔记
- [x] 11.4 实现工具栏：缩放按钮（+/-）、聚焦重置按钮、筛选下拉（全部/活跃/归档）、关联深度滑块
- [x] 11.5 实现图例组件：活跃笔记/归档笔记/显式链接/AI 推荐 视觉编码说明
- [x] 11.6 创建 graph Pinia Store（frontend/src/stores/graph.ts）：nodes、edges 数据管理
- [x] 11.7 安装前端 D3.js 依赖（npm install d3 @types/d3）
- [x] 11.8 注册 /graph 路由

## 12. 前端 — 编辑器灵感共振面板集成

- [x] 12.1 在编辑器右侧面板（NoteEditorView）中集成灵感共振区域：编辑笔记时展示语义相似的 3-5 篇推荐笔记
- [x] 12.2 灵感共振卡片点击跳转到对应笔记

## 13. CLI — AI 命令

- [x] 13.1 实现 `ureka discover` 命令：调用 GET /api/v1/discovery/random，rich Panel 格式输出，支持 --count 参数
- [x] 13.2 实现 `ureka rediscover` 命令：调用 GET /api/v1/discovery/rediscover，rich Table 格式输出排名列表
- [x] 13.3 实现 `ureka ask "<question>"` 命令：调用 RAG Chat API（非流式 HTTP 或流式输出），rich 格式化引用来源
- [x] 13.4 在 setup 命令配置检查时增加 AI Provider 可用性检测提示

## 14. 集成测试与验收

- [x] 14.1 端到端验证：笔记创建 → embedding 自动生成（检查 note_embeddings 表）→ 语义搜索可检索
- [x] 14.2 端到端验证：发现页三区域数据正确加载、交互正常
- [x] 14.3 端到端验证：Chat UI WebSocket 流式对话正常、引用笔记可点击跳转
- [x] 14.4 端到端验证：知识图谱节点/连线渲染正确、交互流畅
- [x] 14.5 端到端验证：CLI discover/rediscover/ask 命令可用
- [x] 14.6 OpenAI + Ollama 双 Provider 切换验证
