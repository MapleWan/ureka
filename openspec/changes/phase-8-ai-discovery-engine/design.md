## Context

ureka 已完成 Phase 1-7，具备完整的笔记 CRUD、标签分类、全文搜索（tsvector + jieba + GIN 索引）、附件、每日笔记、前端 UI（暗色模式、响应式）和 CLI 工具。当前 `config.py` 已预留 AI 配置项（`AI_PROVIDER`、`AI_API_KEY`、`AI_BASE_URL`、`EMBEDDING_MODEL`、`CHAT_MODEL`），但尚未实现任何 AI 服务或 API。

Phase 8 需要在现有基础上引入 AI 能力，核心挑战在于：(1) embedding 生成与存储需在不大幅增加笔记保存延迟的前提下完成；(2) 多信号融合排序需在语义、标签、链接三个维度间合理权衡；(3) RAG 流式对话需处理好 WebSocket 连接管理和 LLM 流式输出的 token 级转发。

数据库已启用 pgvector 扩展（Docker Compose 使用 `pgvector/pgvector:pg16` 镜像），但尚未创建向量相关的表和索引。

## Goals / Non-Goals

**Goals:**
- 为每条笔记生成并持久化 embedding 向量，支持后续语义检索
- 实现语义搜索（cosine 相似度）并与全文搜索融合（RRF 混合排序）
- 实现发现引擎的四种模式：今日重发现、灵感共振、随机邂逅、多信号融合排序
- 实现 RAG 对话，支持 WebSocket 流式输出和笔记引用
- 构建前端 DiscoveryWall、Chat UI、知识图谱三个新页面
- CLI 增加 `discover`、`rediscover`、`ask` 三个命令
- 支持 OpenAI 和 Ollama 双 AI Provider，通过配置/用户偏好动态切换

**Non-Goals:**
- 不实现多用户共享知识库或协作功能
- 不实现图片/附件的语义索引（仅索引笔记文本内容）
- 不实现对话的多轮记忆摘要（使用简单的历史消息窗口截断）
- 不实现知识图谱的自动布局算法调优（使用 D3.js 默认力导向布局）
- 不实现 embedding 模型的微调或本地训练
- 不实现实时协同编辑

## Decisions

### D1: AI Provider 抽象层设计

**选择**：统一的 `BaseAIProvider` 抽象基类，定义 `embed()` 和 `chat()` 两个核心方法，`OpenAIProvider` 和 `OllamaProvider` 分别实现。

**备选方案**：
- 直接使用 OpenAI SDK 忽略 Ollama → 放弃了本地模型灵活性，与项目 ADR 中"优先支持 Ollama 本地模型"矛盾
- 使用 LangChain/LlamaIndex → 引入重型框架，对当前需求而言过度抽象，增加调试难度

**理由**：自建轻量抽象层保持对 provider 细节的控制，两个方法覆盖当前全部需求，未来增加 provider 只需新增一个子类。OpenAI SDK 兼容 OpenAI API 格式，Ollama 也兼容此格式，因此 `OpenAIProvider` 通过配置 `base_url` 即可同时支持 OpenAI 和 Ollama。

### D2: Embedding Pipeline 异步架构

**选择**：使用 FastAPI `BackgroundTasks` 在笔记创建/更新 API 响应后异步触发 embedding 生成，不阻塞用户请求。

**备选方案**：
- 同步生成 → 笔记保存延迟显著增加（embedding API 调用需 200-500ms），用户体验差
- Celery/Redis Queue → 当前项目规模下过度设计，增加运维复杂度；开发计划中标记为"Phase 8 后期评估"

**理由**：BackgroundTasks 零额外基础设施，适合单人/小团队场景。缺点是不保证 delivery（进程重启丢任务），但通过"笔记查询时检查 embedding 是否存在并按需生成"的 lazy 补偿机制缓解。若后续量大，迁移到 Celery 的成本可控（抽取接口即可）。

### D3: 文本分块策略

**选择**：按 Markdown 段落/标题边界分块（`\n\n` 和 `## ` 为自然断点），chunk_size=512 tokens，overlap=50 tokens，不截断代码块。

**备选方案**：
- 固定字符数分块 → 可能在句子/段落中间截断，语义碎片化
- 按句子分块 → 对中文句子边界检测不准，且笔记天然以段落为信息单元

**理由**：笔记的段落结构本身就是语义边界，尊重 Markdown 结构可以保证每个 chunk 是自包含的信息单元。512 tokens 在大段笔记（~2000 字中文约 1500 tokens）中产生约 3-4 个 chunks，检索粒度适中。

### D4: 混合搜索融合算法

**选择**：使用 Reciprocal Rank Fusion (RRF) 融合全文搜索和语义搜索结果，`RRF_score = Σ 1/(k + rank_i)`，k=60。

**备选方案**：
- 加权线性组合 → 两个搜索的分数尺度不同（全文是 ts_rank 归一化分数，语义是 cosine 相似度），直接加权需要先归一化，引入额外复杂度
- 仅用语义搜索 → 丢失精确关键词匹配能力（如搜索代码片段、API 名称）

**理由**：RRF 是无参数的 rank-based 融合方法，不依赖原始分数的尺度，在实践中表现稳定。k=60 是经验默认值，用于平滑高排名项的权重差异。

### D5: 发现引擎多信号融合

**选择**：最终推荐分数 = α·cosine_sim + β·jaccard_tag + γ·(1 / (1 + bfs_distance))，α=0.5, β=0.3, γ=0.2。

**备选方案**：
- 学习排序（Learning to Rank）→ 需要标注数据，当前阶段不可行
- 仅用单一信号 → 丢失多维度信息

**理由**：三信号互补——语义相似度捕获内容层面的关联，标签共现捕获人工分类层面的关联，链接拓扑捕获显式引用关系。权重偏向语义（0.5）因为这是发现"隐藏关联"的核心信号，标签（0.3）和链接（0.2）作为补充。权重可通过环境变量调节。

### D6: RAG Pipeline 设计

**选择**：Query → Embedding → pgvector Top-K 检索（K=5）→ 拼接上下文到 System Prompt → LLM 流式生成 → WebSocket token 转发。

**备选方案**：
- ReAct Agent 模式 → 复杂度高，需要工具调用循环，对当前"基于知识库回答问题"的需求过度
- 仅用 LLM 不带检索 → 无法利用用户知识库内容，失去 ureka 的核心价值

**理由**：标准 RAG 模式足以满足"向知识库提问"的需求。K=5 在上下文窗口（~4K tokens reserved for context）和召回质量间平衡。System Prompt 包含检索到的笔记片段和引用来源，LLM 被指示在回答中引用具体笔记。

### D7: WebSocket 认证策略

**选择**：WebSocket 连接时通过 `token` 查询参数传递 JWT access_token，服务端在 `connect` 事件中验证。

**备选方案**：
- Cookie 认证 → WebSocket 握手阶段浏览器不自动发送 Cookie（需额外处理），且跨域场景复杂
- 连接后首次消息认证 → 增加协议复杂度，且连接建立到认证之间存在未授权窗口

**理由**：查询参数传递 token 是 WebSocket 认证的常见实践，简单直接，FastAPI WebSocket 可直接在 connect 中调用现有的 `get_current_user` 逻辑。

### D8: 前端知识图谱渲染

**选择**：使用 D3.js force simulation 渲染力导向图，节点表示笔记，连线表示关联（实线=显式链接，虚线=AI 推荐关联），节点大小表示关联度。

**备选方案**：
- vis-network → API 更简单但定制化受限，力导向布局控制较弱
- ECharts → 关系图类型支持有限，更适合统计图表
- Cytoscape.js → 功能强大但包体积大（~400KB gzip），对知识图谱场景过度

**理由**：D3.js 已在项目依赖中（前端骨架搭建时安装），力导向图控制力强，社区资源丰富。节点数在个人知识库规模下（<1000）性能足够。

### D9: Chat UI 流式输出实现

**选择**：前端使用原生 WebSocket API 连接后端，接收 JSON 格式的 token 消息，逐字追加到 AI 消息气泡中。发送前显示 amber 脉冲动画，接收完成后移除动画。

**备选方案**：
- SSE (Server-Sent Events) → 浏览器原生支持自动重连，但仅单向（server→client），未来如需中断生成需要额外 HTTP 端点
- HTTP 分块传输 → 兼容性好但不如 WebSocket 语义清晰

**理由**：WebSocket 双向通道为未来扩展留空间（如中断生成、对话分支）。FastAPI 原生支持 WebSocket，实现成本低。

## Risks / Trade-offs

- **[R1] BackgroundTasks 丢失 embedding 任务**：进程重启时未完成的 BackgroundTasks 会丢失 → Mitigation：笔记查询 API 检查 embedding 是否存在，缺失时触发按需生成（lazy embedding）
- **[R2] pgvector IVFFlat 索引在大数据量下召回率下降**：IVFFlat 是近似索引，检索精度随数据量增长而降低 → Mitigation：设置 probes 参数平衡精度/性能（默认 probes=1，可调到 10+）；数据量超过 100K vectors 时迁移到 HNSW 索引（pgvector 0.5+ 支持）
- **[R3] LLM API 调用延迟影响 RAG 体验**：OpenAI API 流式响应首 token 延迟可能 1-3s → Mitigation：前端显示 amber 脉冲动画缓解等待焦虑；Ollama 本地模型降低网络延迟
- **[R4] AI API 调用成本**：embedding + chat 持续调用可能超出预算 → Mitigation：embedding 结果持久化避免重复生成；设置用户级别的用量上限；Ollama 零成本备选
- **[R5] 前端知识图谱在大笔记量下性能下降**：D3.js 力导向模拟在 >500 节点时可能卡顿 → Mitigation：默认仅展示当前笔记的 1-2 度邻居；提供聚焦模式；使用 Web Worker 运行 simulation

## Open Questions

1. **Ollama embedding 维度**：Ollama 常用模型（如 nomic-embed-text）输出 768 维，而 OpenAI text-embedding-3-small 输出 1536 维。是否需要统一维度？建议方案：pgvector 列使用可变维度，根据实际使用的模型动态适配，但在切换模型时需要重建所有 embedding。

2. **对话历史窗口大小**：RAG 对话中保留多少轮历史消息？建议方案：保留最近 10 轮对话（约 20 条消息），加上当前检索的笔记上下文，控制总 token 在 LLM 上下文窗口的 70% 以内。

3. **发现引擎定时任务**：今日重发现是否需要每日定时预计算？建议方案：初期采用请求时实时计算（笔记量 <1000 时足够快），后续评估是否需要定时预计算 + 缓存。
