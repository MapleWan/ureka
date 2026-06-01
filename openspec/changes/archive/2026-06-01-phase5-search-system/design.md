## 背景（Context）

Phase 4（标签/分类）已完成。Note 模型在 PostgreSQL 中存储 `title`（String 500）、`excerpt`（String 500）和 `content`（Text）。笔记同时将内容写入文件系统的 `.md` 文件。应用目前没有任何搜索能力 —— 用户只能通过标签/分类浏览或翻页查看列表。随着笔记库增长，全文搜索变得必不可少。

**当前状态：**
- notes 表字段：`id`、`user_id`、`title`、`content`、`excerpt`、`word_count`、`is_pinned`、`is_archived`、`deleted_at`、`category_id`、`created_at`、`updated_at`
- 无 tsvector 列、无 GIN 索引、无搜索服务
- 前端无搜索栏、无搜索结果视图、无键盘快捷键弹层
- CLI 仅有 notes 和 setup 命令

**约束条件：**
- 必须在现有 PostgreSQL 上实现（不引入 Elasticsearch/Meilisearch 等额外基础设施）
- 必须支持中文文本搜索（用户主要语言）
- 必须遵循现有 service 层模式（`note_service.py`、`tag_service.py` 等）
- 必须遵循现有 API 约定（前缀 `/api/v1`、统一响应格式）

## 目标 / 非目标（Goals / Non-Goals）

**目标：**
- 跨笔记标题、摘要和正文的全文搜索，支持相关性排序
- 中文分词，保证 CJK 搜索准确性
- GIN 索引 tsvector，在 1 万条笔记以内实现 100ms 以下查询性能
- 搜索 API 端点，支持高亮摘要和分页
- 全局搜索弹层（Ctrl+K），支持键盘导航
- 侧边栏快捷搜索输入框，可跳转至完整结果页
- CLI `ureka search` 命令

**非目标：**
- 语义/向量搜索（Phase 8）
- 附件内容搜索
- 跨外部源的联合搜索
- PDF/Office 附件内搜索
- 实时协作搜索索引

## 决策（Decisions）

### 决策 1：PostgreSQL tsvector + jieba（不用 Elasticsearch，不用 zhparser）

**选择**：使用 PostgreSQL 内置的 `tsvector`/`tsquery`，配合 jieba 进行中文分词。在笔记写入时预计算 tsvector 列并存储。

**备选方案评估：**
- **Elasticsearch**：增加基础设施复杂度（Docker Compose 中多一个服务、多一套数据同步机制）。对单人/小团队规模来说是过度设计。
- **zhparser PostgreSQL 扩展**：需要在 pgvector Docker 镜像中编译安装 C 扩展。跨环境脆弱，CI 测试困难。
- **pg_bigm / pg_trgm**：基于三元组，适合子串匹配，但对中文缺乏语言学级别的分词质量。

**理由**：jieba 是事实上的 Python 中文分词标准库 —— 成熟、维护良好、零 C 依赖。在 Python 端（service 层，笔记保存时）进行分词，结果以纯 `tsvector` 形式存储，无需数据库扩展即可完全控制。方案：jieba 分词 → 构建文本搜索向量字符串 → 由 PostgreSQL 的 `to_tsvector('simple', ...)` 建立索引（使用 `simple` 配置避免英文词干提取影响中文文本）。

### 决策 2：在 service 层写入时生成 tsvector

**选择**：在 `note_service.py` 的 create/update 操作中生成 tsvector，而非使用数据库触发器。

**理由**：
- jieba 分词在 Python 中执行 —— 无法从 PG 触发器调用
- service 层生成将所有业务逻辑集中在一处
- 更容易调试、测试和修改分词流水线
- 与现有 service 层模式一致（`note_service.py` 协调 DB + 文件系统）

### 决策 3：全局搜索采用命令面板模式（Ctrl+K）

**选择**：通过 Ctrl+K 唤起的模态弹层，灵感来源于 VS Code 命令面板和 Linear 的搜索。

**理由**：
- 从应用任意位置键盘即时访问
- 无需先导航到搜索页面
- 输入即搜，API 调用带防抖
- 键盘导航（↑↓ Enter Esc）面向高效用户
- 可进一步跳转至完整搜索结果页浏览

### 决策 4：搜索 API 使用 GET /api/v1/search + 查询参数

**选择**：单一 `GET /api/v1/search?q=&page=&page_size=` 端点，不使用 POST。

**理由**：
- 搜索是读操作 —— GET 语义正确
- 查询参数可缓存（后续可加 Redis 缓存层）
- 与现有列表端点一致（`GET /api/v1/notes?page=&page_size=`）
- `type` 参数预留扩展（Phase 8 中 `fulltext` | `semantic` | `hybrid`）

### 决策 5：tsvector 作为独立的生成列

**选择**：在 `notes` 表添加带索引的 `search_vector` tsvector 列，由 service 层在写入时填充。

该列存储预分词文本：jieba 分词后的标题 + 摘要 + 正文，传入 `to_tsvector('simple', ...)`。GIN 索引使得 `@@` 查询高效执行。

**查询模式：**
```sql
SELECT *, ts_rank(search_vector, query) AS rank
FROM notes
WHERE user_id = $1
  AND deleted_at IS NULL
  AND search_vector @@ plainto_tsquery('simple', $2)
ORDER BY rank DESC
LIMIT $3 OFFSET $4;
```

相关性加权通过在构建搜索向量字符串时，将标题 token 重复 3 遍、摘要 token 重复 2 遍来实现（tsvector 的 A 值加权）。

## 风险 / 取舍（Risks / Trade-offs）

- **[风险] jieba + 'simple' 配置的中文搜索精度**：使用 `simple` 而非中文专用配置意味着失去了基于词典的词干提取。缓解：jieba 负责分词，`simple` 原样保留所有 token。上线前用真实中文笔记测试。
- **[风险] GIN 索引写入开销**：每次笔记创建/更新触发 tsvector 重建。缓解：GIN 索引针对读多写少优化；对于单人笔记应用（每秒几条笔记，而非每秒数千条），写入开销可接受。
- **[风险] 内容迁移后搜索向量列过时**：如果 jieba 词典变更，已有向量将过时。缓解：后续添加 `ureka reindex` CLI 命令（或管理端点）来重建所有搜索向量。
- **[取舍] 纯文件系统变更不触发实时索引更新**：如果内容直接在文件系统上修改（绕过 API），搜索索引不会更新。缓解：这是现有约定 —— 所有变更通过 API 进行。CLI 命令使用 API 客户端。

## 待解决问题（Open Questions）

- tsvector 列是直接加在 `notes` 表上，还是用单独的 `search_index` 表？→ **暂定**：先加在 `notes` 表上保持简单；如果 GIN 索引争用成为问题，后续再拆到独立表。
- 搜索结果是否包含软删除的笔记？→ 不包含，与其他列表端点一致，过滤 `deleted_at IS NULL`。
