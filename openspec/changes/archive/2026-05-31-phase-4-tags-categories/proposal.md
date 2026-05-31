## Why

笔记系统当前缺少组织和分类能力——用户无法给笔记打标签或归入多级分类，导致知识库膨胀后难以浏览和检索。Phase 3 已完成笔记核心 CRUD，现在需要立即补齐标签与分类这两项关键组织维度，让用户能够高效管理不断增长的笔记集合。

## What Changes

- **新增 Tag 数据模型**：tags 表（id, user_id, name, color, description）+ note_tags 多对多关联表
- **新增 Category 数据模型**：categories 表（id, user_id, name, parent_id 自引用, sort_order），支持无限层级树形结构
- **新增标签 CRUD API**：`/api/v1/tags` 端点（创建/列表/更新/删除），用户隔离
- **新增分类 CRUD API**：`/api/v1/categories` 端点（创建/列表/更新/删除），树形读取，支持拖拽排序
- **新增笔记-标签关联 API**：关联/取消笔记标签 `POST/DELETE /api/v1/notes/{id}/tags`
- **笔记列表支持按标签过滤**：`GET /api/v1/notes?tag_id=xxx`
- **Note model 扩展**：添加 category_id 外键，支持笔记归属分类
- **前端标签管理页**：TagManagerView — 标签列表 + 创建/编辑弹窗
- **前端分类管理页**：CategoryManagerView — 树形分类展示 + CRUD
- **前端标签选择器**：TagSelector 组件 — 编辑器内多选标签
- **前端分类选择器**：CategorySelector 组件 — 编辑器内单选分类
- **前端状态管理**：Tags Store + Categories Store（Pinia）

## Capabilities

### New Capabilities

- `tags-crud`: 标签数据模型、CRUD API 端点、标签与笔记的多对多关联管理
- `categories-crud`: 分类数据模型（树形结构）、CRUD API 端点、排序管理
- `note-tags-categories`: 笔记列表按标签过滤、笔记详情携带标签和分类信息、编辑器内选择标签和分类

### Modified Capabilities

- `notes-api`: 笔记创建/更新时支持传入 tag_ids 和 category_id，笔记列表支持 tag_id 过滤参数，笔记详情响应包含 tags 列表和 category 信息
- `notes-ui-editor`: 编辑器右侧面板集成 TagSelector 和 CategorySelector 组件
- `notes-ui-list`: NoteCard 卡片展示标签 pills，列表页增加按标签过滤的交互

## Impact

- **新增文件**：`backend/app/models/tag.py`, `backend/app/models/category.py`, `backend/app/services/tag_service.py`, `backend/app/services/category_service.py`, `backend/app/schemas/tag.py`, `backend/app/schemas/category.py`, `backend/app/api/v1/endpoints/tags.py`, `backend/app/api/v1/endpoints/categories.py`, Alembic migration 文件, `frontend/src/views/TagManagerView.vue`, `frontend/src/views/CategoryManagerView.vue`, `frontend/src/components/common/TagSelector.vue`, `frontend/src/components/common/CategorySelector.vue`, `frontend/src/stores/tags.ts`, `frontend/src/stores/categories.ts`
- **修改文件**：`backend/app/models/note.py`（添加 category_id 外键）, `backend/app/models/__init__.py`, `backend/app/schemas/note.py`（扩展字段）, `backend/app/api/v1/router.py`, `backend/app/api/v1/endpoints/notes.py`, `backend/app/services/note_service.py`, `frontend/src/views/NoteEditorView.vue`, `frontend/src/views/NoteListView.vue`, `frontend/src/components/note/NoteCard.vue`, `frontend/src/stores/editor.ts`, `frontend/src/stores/notes.ts`
- **数据库变更**：新增 tags, note_tags, categories 三张表 + notes 表添加 category_id 列（Migration）
- **无破坏性变更**：所有新增均为可选功能，不影响现有笔记 CRUD 逻辑
