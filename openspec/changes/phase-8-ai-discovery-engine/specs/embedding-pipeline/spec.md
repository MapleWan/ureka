## ADDED Requirements

### Requirement: AI Provider 抽象层
系统 SHALL 提供统一的 AI Provider 抽象层，支持 OpenAI 和 Ollama 双 provider。`BaseAIProvider` 抽象基类 SHALL 定义 `embed(text: str) -> list[float]` 和 `chat(messages: list[dict], stream: bool) -> ...` 两个核心方法。`OpenAIProvider` 通过配置 `base_url` 同时支持 OpenAI API 和 Ollama API（二者兼容 OpenAI 格式）。

#### Scenario: 使用 OpenAI provider 生成 embedding
- **WHEN** 配置 `AI_PROVIDER=openai`，调用 `embed("学习FastAPI框架")`
- **THEN** OpenAI API 返回 1536 维（text-embedding-3-small）或指定模型维度的向量

#### Scenario: 使用 Ollama provider 生成 embedding
- **WHEN** 配置 `AI_PROVIDER=ollama` 且 `AI_BASE_URL=http://localhost:11434/v1`，调用 `embed("学习FastAPI框架")`
- **THEN** Ollama 本地 API 返回对应模型维度的向量（如 nomic-embed-text 返回 768 维）

#### Scenario: 动态切换 AI Provider
- **WHEN** 用户在偏好设置中修改 `AI_PROVIDER` 从 `openai` 切换到 `ollama`
- **THEN** 后续 embedding 和 chat 请求使用新的 provider，无需重启服务

### Requirement: 笔记 Embedding 存储
系统 SHALL 在 `note_embeddings` 表中存储笔记的向量嵌入。表结构 SHALL 包含 `id`、`note_id`（外键引用 notes.id，CASCADE 删除）、`chunk_index`（分块序号）、`embedding`（pgvector vector 类型）、`model`（生成模型名称）、`token_count`（chunk token 数）、`created_at`。SHALL 在 `embedding` 列上创建 IVFFlat 索引。

#### Scenario: 笔记创建后生成 embedding
- **WHEN** 用户创建一篇新笔记
- **THEN** 系统在后台异步生成 embedding 并写入 note_embeddings 表，每个 chunk 一条记录

#### Scenario: 笔记更新后重新生成 embedding
- **WHEN** 用户更新笔记的标题或内容
- **THEN** 系统删除该笔记的所有旧 embedding 记录，异步重新生成

#### Scenario: 笔记删除后级联删除 embedding
- **WHEN** 笔记被软删除或物理删除
- **THEN** 对应的 note_embeddings 记录被级联删除

### Requirement: Embedding 异步生成 Pipeline
系统 SHALL 使用 FastAPI BackgroundTasks 在笔记创建/更新 API 响应后异步触发 embedding 生成，不阻塞用户请求。笔记查询 API SHALL 在 embedding 缺失时按需触发 lazy 生成。

#### Scenario: 异步生成不阻塞笔记保存
- **WHEN** 用户通过 POST /api/v1/notes 创建笔记
- **THEN** API 在笔记保存到 DB 后立即返回 201，embedding 在后台生成

#### Scenario: Lazy embedding 补偿
- **WHEN** 用户查询笔记详情，而该笔记的 embedding 尚未生成（如 BackgroundTasks 丢失）
- **THEN** 系统在后台触发 embedding 生成，不阻塞当前查询

### Requirement: 文本分块策略
系统 SHALL 按 Markdown 结构边界分块笔记内容：优先以 `\n\n`（段落）和 `## `（标题）为断点，chunk_size=512 tokens，overlap=50 tokens。代码块（\`\`\` 包裹区域）SHALL 不截断。

#### Scenario: 短笔记不分割
- **WHEN** 笔记内容少于 512 tokens
- **THEN** 生成单个 chunk（chunk_index=0），包含完整笔记内容

#### Scenario: 长笔记按段落分块
- **WHEN** 笔记内容为 1500 tokens，包含多个段落
- **THEN** 生成约 3 个 chunks，每个在段落边界处截断，相邻 chunk 有 50 tokens 重叠

#### Scenario: 代码块不被截断
- **WHEN** 笔记包含一个 200 tokens 的代码块，位于 chunk 边界附近
- **THEN** 代码块整体归入前一个或后一个 chunk，不被从中截断

### Requirement: AI 配置管理
系统 SHALL 支持通过环境变量（`.env`）配置全局 AI Provider 和模型，同时允许用户在偏好设置中覆盖 Provider 和模型选择。用户偏好 SHALL 优先于全局配置。

#### Scenario: 全局配置生效
- **WHEN** `.env` 中设置 `AI_PROVIDER=openai`、`CHAT_MODEL=gpt-4o-mini`
- **THEN** 所有用户的 AI 请求默认使用 OpenAI + gpt-4o-mini

#### Scenario: 用户偏好覆盖全局配置
- **WHEN** 用户在设置页选择 `AI_PROVIDER=ollama`、`CHAT_MODEL=llama3.1`
- **THEN** 该用户的 AI 请求使用 Ollama + llama3.1，其他用户仍使用全局配置

### Requirement: Embedding 模型维度自适应
系统 SHALL 支持不同维度的 embedding 模型。`note_embeddings.embedding` 列 SHALL 接受任意维度向量。切换模型时 SHALL 提供全量重建 embedding 的功能。

#### Scenario: 切换模型后重建 embedding
- **WHEN** 管理员将 EMBEDDING_MODEL 从 text-embedding-3-small (1536d) 切换为 nomic-embed-text (768d)，触发全量重建
- **THEN** 所有笔记的 embedding 使用新模型重新生成，旧向量被替换
