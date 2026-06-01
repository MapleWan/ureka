## ADDED Requirements

### Requirement: ChatSession 数据模型
系统 SHALL 在 `chat_sessions` 表中存储对话会话。表结构 SHALL 包含 `id`（UUID 主键）、`user_id`（外键引用 users.id）、`title`（对话标题，AI 自动生成）、`model`（使用的 LLM 模型名称）、`created_at`、`updated_at`。`title` 字段 SHALL 在首条消息后由 AI 自动生成。

#### Scenario: 创建对话会话
- **WHEN** 用户发起新对话
- **THEN** 创建 chat_session 记录，title 初始为空或默认值"新对话"

#### Scenario: AI 自动命名对话
- **WHEN** 对话中产生首条 AI 回复后
- **THEN** 系统异步调用 LLM 根据首轮对话内容生成简短标题（不超过 20 字），更新 chat_session.title

### Requirement: ChatMessage 数据模型
系统 SHALL 在 `chat_messages` 表中存储对话消息。表结构 SHALL 包含 `id`（UUID 主键）、`session_id`（外键引用 chat_sessions.id，CASCADE 删除）、`role`（枚举：user/assistant/system）、`content`（消息文本）、`references`（JSONB，引用的笔记 ID 和标题列表）、`token_count`（消息 token 估算数）、`created_at`。

#### Scenario: 存储用户消息
- **WHEN** 用户发送对话消息
- **THEN** 创建 role=user 的 chat_message 记录

#### Scenario: 存储 AI 回复含笔记引用
- **WHEN** AI 回复引用了 2 篇笔记
- **THEN** 创建 role=assistant 的 chat_message，references 字段包含引用的笔记 ID、标题和相似度分数

### Requirement: 对话 Session CRUD API
系统 SHALL 提供对话会话管理 API。`GET /api/v1/chat/sessions` 返回当前用户的会话列表（按 updated_at 降序）。`POST /api/v1/chat/sessions` 创建新会话。`DELETE /api/v1/chat/sessions/{id}` 删除会话及其所有消息。`GET /api/v1/chat/sessions/{id}` 返回会话详情。

#### Scenario: 获取对话列表
- **WHEN** 用户请求 GET /api/v1/chat/sessions
- **THEN** 返回用户的所有对话会话列表，含 id、title、model、消息数量、created_at、updated_at

#### Scenario: 删除对话会话
- **WHEN** 用户请求 DELETE /api/v1/chat/sessions/{id}
- **THEN** 该会话及其所有消息被删除，返回 204

#### Scenario: 用户隔离对话会话
- **WHEN** 用户 A 尝试访问用户 B 的对话会话
- **THEN** 返回 HTTP 404（非 403，不暴露会话存在性）

### Requirement: RAG Pipeline
系统 SHALL 实现 RAG Pipeline：query → embedding → pgvector 检索 Top-K（K=5）→ 拼接上下文到 System Prompt → LLM 流式生成。System Prompt SHALL 包含检索到的笔记片段、笔记标题、引用索引。LLM SHALL 被指示在回答中标注引用来源（如 `[1]`、`[2]`）。

#### Scenario: RAG 回答引用笔记
- **WHEN** 用户问"我之前关于 Docker 部署有什么笔记？"
- **THEN** RAG Pipeline 检索相关笔记片段，LLM 生成回答并标注引用的笔记标题和来源

#### Scenario: 知识库无相关内容
- **WHEN** 用户询问的内容在知识库中无匹配笔记（cosine 相似度最高分 < 0.3）
- **THEN** LLM 回复"知识库中暂无相关内容"，不进行幻觉回答

### Requirement: WebSocket 流式对话
系统 SHALL 提供 `WS /api/v1/chat/sessions/{session_id}/stream` WebSocket 端点。客户端连接时通过 `token` 查询参数认证。服务端 SHALL 以 JSON 格式逐 token 推送 LLM 生成内容，格式为 `{"type": "token", "content": "..."}`。生成完成时发送 `{"type": "done", "references": [...]}`。发生错误时发送 `{"type": "error", "message": "..."}`。

#### Scenario: WebSocket 流式接收 token
- **WHEN** 用户通过 WebSocket 发送消息 `{"content": "什么是FastAPI？"}`
- **THEN** 服务端逐 token 返回 LLM 生成内容，每个 token 作为独立 JSON 消息推送

#### Scenario: WebSocket 认证失败
- **WHEN** 客户端连接时未提供有效 token
- **THEN** 服务端返回 `{"type": "error", "message": "认证失败"}` 后关闭连接

#### Scenario: 引用笔记随完成消息返回
- **WHEN** LLM 生成完成
- **THEN** 服务端发送 `{"type": "done", "references": [{"note_id": "...", "title": "...", "excerpt": "..."}]}`

#### Scenario: 生成过程中出错
- **WHEN** LLM API 调用失败（如超时、配额耗尽）
- **THEN** 服务端发送 `{"type": "error", "message": "AI 服务暂时不可用，请稍后重试"}`，保持连接打开

### Requirement: 历史消息 API
系统 SHALL 提供 `GET /api/v1/chat/sessions/{session_id}/messages` 端点，支持分页加载对话历史。参数 SHALL 包含 `page`（默认 1）、`page_size`（默认 50）。消息 SHALL 按 created_at 升序排列（最早的消息在前）。

#### Scenario: 分页加载历史消息
- **WHEN** 对话有 120 条消息，请求 `GET /.../messages?page=1&page_size=50`
- **THEN** 返回最早的 50 条消息，响应包含 `total=120`、`page=1`、`page_size=50`

#### Scenario: 空对话返回空列表
- **WHEN** 新创建的对话还没有消息
- **THEN** 响应返回 items=[]，total=0

### Requirement: Chat Service
系统 SHALL 创建 `chat_service.py`，封装对话管理、RAG Pipeline、消息存储和 LLM 交互逻辑。ChatService SHALL 与 AIService 协作完成 embedding 检索和 LLM 生成。

#### Scenario: ChatService 管理对话生命周期
- **WHEN** 用户发送消息到某会话
- **THEN** ChatService 保存消息 → 执行 RAG Pipeline → 流式返回 LLM 回复 → 保存 AI 回复 → 触发会话标题更新
