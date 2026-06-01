# Phase 6: 附件与每日笔记

## Why

当前系统已具备笔记 CRUD、标签分类和全文搜索功能，但缺少两个 MVP 关键能力：**附件上传**（图片拖拽/粘贴插入编辑器）和**每日笔记**（按日期组织的日记式笔记）。这两个功能是 MVP（M6）的最后拼图——完成后 ureka 将具备完整的基础知识库能力，用户可以日常使用。

## What Changes

### 附件系统
- 新增 `attachments` 数据表、模型和 API（上传/下载/删除/列表）
- 文件存储扩展为 `/data/attachments/{user_id}/{uuid}.ext` 目录结构
- **file_storage 服务扩展**：新增附件文件读写、MD5 去重支持
- **编辑器增强**：支持拖拽和 Ctrl+V 粘贴图片自动上传，插入 Markdown 图片语法
- 编辑器右侧面板附件列表组件展示已关联附件
- 附件类型和大小限制（图片 ≤ 10MB，文档 ≤ 50MB）

### 每日笔记
- 新增 `daily_notes` 数据表、模型和 API（按日期读写/列表/月度概览）
- 每个用户每天唯一一条每日笔记（user_id + date 联合唯一约束）
- 前端每日笔记页面实现：日期导航、编辑器、心情选择器、AI 摘要占位
- 月度日历指示器：标记有笔记的日期
- CLI `ureka daily` 命令

## Capabilities

### New Capabilities
- `attachments-api`: 附件上传、下载、删除、列表 API，文件存储，MD5 去重
- `attachments-ui`: 编辑器内拖拽/粘贴上传图片，附件管理组件
- `daily-notes-api`: 每日笔记按日期 CRUD、月度列表 API
- `daily-notes-ui`: 每日笔记页面，日期导航，月度指示器

### Modified Capabilities
- `notes-storage`: file_storage 服务扩展为支持附件文件的读写（新增附件目录结构，不影响现有笔记文件逻辑）
- `notes-ui-editor`: 编辑器右侧面板新增附件列表展示；编辑器新增图片拖拽/粘贴上传能力；编辑器 Store 扩展附件状态管理
- `cli-setup`: 新增 `ureka daily` 子命令

## Impact

### 后端影响
- **新增模型**: `backend/app/models/attachment.py`, `backend/app/models/daily_note.py`
- **新增 Schema**: `backend/app/schemas/attachment.py`, `backend/app/schemas/daily_note.py`
- **新增服务**: `backend/app/services/attachment_service.py`, `backend/app/services/daily_service.py`
- **新增端点**: `backend/app/api/v1/endpoints/attachments.py`, `backend/app/api/v1/endpoints/daily.py`
- **修改服务**: `backend/app/services/file_storage.py`（扩展附件文件读写）
- **新增迁移**: Alembic 迁移文件（attachments 表 + daily_notes 表）
- **新增 CLI**: `backend/app/cli/daily.py`（ureka daily 命令）
- **修改路由**: `backend/app/api/v1/router.py`（注册新端点）

### 前端影响
- **修改视图**: `DailyNoteView.vue`（从骨架屏实现为完整页面）
- **修改组件**: `NoteEditorView.vue`（集成附件上传、附件列表）
- **新增 Store**: `stores/attachments.ts`, `stores/dailyNotes.ts`
- **修改 Store**: `stores/editor.ts`（扩展附件状态）
- **修改类型**: `types/index.ts`（确认附件和每日笔记类型与后端对齐）
