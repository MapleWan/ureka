## Context

Phase 1 已完成项目脚手架和数据库基础，Phase 2 已完成用户认证系统（注册/登录/JWT/API Key）。当前状态：用户认证后可登录，但笔记列表和编辑器是空白占位页。Phase 3 需要从零构建笔记 CRUD 全链路。

**现有架构模式**（需保持一致）：
- 后端：FastAPI + 异步 SQLAlchemy 2.0 + Pydantic v2 + Alembic 手动迁移
- 前端：Vue 3 Composition API + Pinia + UnoCSS + TypeScript
- CLI：Click + api_request 工具（目前仅支持 GET/POST/DELETE）
- API 规范：`{"code": 0, "message": "ok", "data": ...}` 统一响应封套
- 认证：JWT Bearer Token（前端）、API Key Bearer Token（CLI）

## Goals / Non-Goals

**Goals:**
- 实现笔记完整 CRUD 生命周期（创建 → 列表可见 → 编辑 → 保存 → 内容正确）
- 支持置顶和归档两种笔记组织方式
- 支持列表分页、排序、过滤
- 前端响应式卡片网格（1-3 列）和基础编辑器（textarea + 预览）
- CLI 创建和编辑笔记
- 笔记内容双写（DB + Markdown 文件），确保数据可移植

**Non-Goals:**
- 标签和分类系统（Phase 4）
- 笔记间双向链接（Phase 4）
- 全文搜索（Phase 5）
- AI 向量嵌入（Phase 6）
- 富文本编辑器 Tiptap/Milkdown（Phase 3.5 仅 textarea + 预览）
- 回收站恢复机制（Phase 7）
- 笔记版本历史

## Decisions

### 1. Note 数据模型：精简 MVP 版

**决策**：首版 Note 模型仅包含核心字段，defer category_id、metadata JSONB、tags 关系、links 关系到后续 Phase。

字段：`id (UUID PK)`, `user_id (FK→users)`, `title (VARCHAR 500)`, `content (TEXT)`, `excerpt (VARCHAR 500)`, `word_count (INTEGER)`, `is_pinned (BOOLEAN)`, `is_archived (BOOLEAN)`, `deleted_at (TIMESTAMPTZ nullable)`, `created_at`, `updated_at`

**理由**：Phase 3 目标是"能增删改查"，过早引入关联表会增加复杂度。精简模型让每个 Phase 的 diff 更清晰。

**备选方案**：按 design.md 完整规格一次建表 → 拒绝，因为 tags/links/embeddings 依赖后续 Phase 的基础设施。

### 2. 软删除策略：deleted_at 时间戳

**决策**：使用 `deleted_at` 字段（nullable DateTime），而非 `is_deleted` boolean。

**理由**：时间戳可支持"30天后自动清理"等未来需求，且查询过滤条件 `deleted_at IS NULL` 与 `is_deleted = FALSE` 性能相同。

### 3. 内容存储：DB + 文件系统双写

**决策**：笔记内容同时存储在 PostgreSQL `content` 列和 `/data/notes/{user_id}/{note_id}.md` 文件中。

**理由**：
- DB 存储支持未来全文搜索（PostgreSQL tsvector / pgvector）
- 文件系统存储确保 Markdown 文件可独立访问、备份、用外部工具编辑
- 双写以 DB 为权威源（primary），文件为镜像（secondary）。文件写入失败不影响 DB 操作成功

### 4. Editor MVP：textarea + marked.js

**决策**：Phase 3 使用 `<textarea>` + `marked` 库实现基础编辑器，暂不集成 Tiptap 或 Milkdown。

**理由**：
- Tiptap/Milkdown 集成需 1-2 天，且引入较重依赖（~200KB+）
- 当前目标是让用户能写 Markdown，textarea 已能满足
- 预览模式通过 marked.js （~20KB）渲染，够用且轻量
- 后续 Phase 可无缝升级为富文本编辑器

### 5. 自动保存：localStorage 草稿

**决策**：编辑器每 30 秒将标题和内容序列化到 `localStorage`。服务器保存仍为手动触发（Ctrl+S / 保存按钮）。

**理由**：避免频繁 API 调用和脏版本管理复杂度。localStorage 草稿仅在"新建笔记但未保存"时生效，已保存笔记的恢复走服务端。

### 6. 列表排序：置顶优先 + 时间排序

**决策**：默认排序为 `is_pinned DESC, updated_at DESC`。支持 sort 参数切换到 `created_at`、`title`。

**理由**：置顶笔记应始终在列表最前面（产品需求），次要排序维度由用户选择。

## Risks / Trade-offs

- **DB 与文件内容不一致** → 文件写入失败不阻塞 DB 操作，以 DB 为准。后续可增加一致性检查命令
- **excerpt 提取不精确** → MVP 用简单正则去 Markdown 语法 + 截断，后续可用 AST 解析
- **并发编辑冲突** → MVP 无冲突检测（单用户场景概率低），后续可加 `updated_at` 乐观锁
- **编辑器无富文本** → textarea 对非技术用户不友好，但符合 ureka "Markdown-first" 定位
- **marked.js XSS 风险** → marked 默认不 sanitize HTML，但用户编辑的是自己的笔记内容，风险可控

## Open Questions

- 是否需要在 Phase 3 就支持 OSS 图片上传？（暂时不需要，图片可本地路径引用）
- 笔记导出格式？（后续 Phase 处理）
