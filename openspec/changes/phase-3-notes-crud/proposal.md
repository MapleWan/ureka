## Why

ureka 目前只有用户认证系统（Phase 2），用户登录后看到的是空的笔记列表占位页。Phase 3 实现笔记核心 CRUD，让 ureka 从一个"能登录的空壳"变成"能写笔记的知识库"——这是产品从 0 到 1 的关键一步。

## What Changes

- 新增 Note 数据库模型和迁移（notes 表，含软删除、置顶、归档支持）
- 新增 7 个笔记 REST API 端点（CRUD + 置顶 + 归档）
- 新增 Markdown 文件存储服务（DB + 文件系统双写）
- 重写笔记列表页（卡片网格、分页、过滤、排序）
- 重写笔记编辑器页（textarea + Markdown 预览、自动保存草稿）
- 新增前端组件：NoteCard、Pagination、MarkdownPreview
- 新增 Pinia stores：notes（列表状态）、editor（编辑器状态）
- 新增 CLI 笔记命令：`ureka notes new` / `ureka notes edit`
- CLI api_request 工具新增 PUT 方法支持

## Capabilities

### New Capabilities
- `notes-api`: 笔记 CRUD REST API（创建、列表、详情、更新、软删除、置顶、归档）
- `notes-storage`: Markdown 文件存储服务（DB + 文件系统双写，自动摘要/字数统计）
- `notes-ui-list`: 前端笔记列表页（响应式卡片网格、分页、过滤排序）
- `notes-ui-editor`: 前端笔记编辑器（标题输入、正文编辑、Markdown 预览、草稿自动保存）

### Modified Capabilities
- `cli-setup`: 扩展 CLI 能力范围，新增笔记相关命令组；api_request 工具新增 PUT 方法

## Impact

- **新增依赖**: `marked`（前端 Markdown 渲染，~20KB）
- **数据库变更**: 新增 `notes` 表（Alembic migration 0004）
- **受影响的后端文件**: models/__init__.py, api/v1/router.py, cli/utils.py, cli/main.py
- **受影响的前端文件**: NoteListView.vue（重写）、NoteEditorView.vue（重写）
- **新增文件**: 后端 5 个 + 前端 6 个 + CLI 1 个 = 12 个
- **不影响**: 现有用户认证流程、现有 API 端点、现有前端组件
