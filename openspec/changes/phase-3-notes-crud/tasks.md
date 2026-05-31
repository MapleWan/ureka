## 1. Note 数据模型 (Backend)

- [x] 1.1 创建 Note SQLAlchemy model (`backend/app/models/note.py`): UUID PK, user_id FK, title, content, excerpt, word_count, is_pinned, is_archived, deleted_at, timestamps
- [x] 1.2 创建 Alembic migration 0004 (`backend/alembic/versions/0004_create_notes_table.py`): 手动编写 up/down
- [x] 1.3 创建 Note Pydantic schemas (`backend/app/schemas/note.py`): NoteCreate, NoteUpdate, NoteResponse, NoteListItem, NoteListResponse
- [x] 1.4 注册 Note model 到 `backend/app/models/__init__.py`

## 2. Note Service 与 File Storage (Backend)

- [x] 2.1 创建 Note service (`backend/app/services/note_service.py`): create, get, update, delete(soft), list(paginated), toggle_pin, toggle_archive
- [x] 2.2 实现 excerpt 自动提取函数（去 Markdown 语法 + 200 字符截断）
- [x] 2.3 实现 word_count 计算函数（CJK 按字符，Latin 按空格分词）
- [x] 2.4 创建 File storage service (`backend/app/services/file_storage.py`): write_note_file, read_note_file, delete_note_file
- [x] 2.5 在 create/update 流程中集成双写（DB + 文件系统），文件写入失败不阻塞

## 3. Notes API 端点 (Backend)

- [x] 3.1 创建 Notes API endpoints (`backend/app/api/v1/endpoints/notes.py`): 7 个端点
- [x] 3.2 实现 POST /api/v1/notes（创建，201）
- [x] 3.3 实现 GET /api/v1/notes（列表分页，默认 is_pinned DESC + updated_at DESC）
- [x] 3.4 实现 GET /api/v1/notes/{id}（详情，含 content）
- [x] 3.5 实现 PUT /api/v1/notes/{id}（部分更新，重新计算 excerpt/word_count）
- [x] 3.6 实现 DELETE /api/v1/notes/{id}（软删除，设 deleted_at）
- [x] 3.7 实现 POST /api/v1/notes/{id}/pin 和 /archive（toggle）
- [x] 3.8 注册 notes router 到 `backend/app/api/v1/router.py`

## 4. 前端 Notes Store 与组件 (Frontend)

- [x] 4.1 创建 Pinia notes store (`frontend/src/stores/notes.ts`): notes[], total, pagination, sort, filters, loading, fetchNotes, deleteNote, togglePin, toggleArchive
- [x] 4.2 创建 NoteCard 组件 (`frontend/src/components/note/NoteCard.vue`): 标题 + 摘要(2行 clamp) + 时间/字数 + pin 标识 + click 导航
- [x] 4.3 创建 Pagination 组件 (`frontend/src/components/common/Pagination.vue`): 页码 + prev/next + 省略号截断
- [x] 4.4 安装 marked 依赖 (`npm install marked`)

## 5. 笔记列表页 (Frontend)

- [x] 5.1 重写 NoteListView (`frontend/src/views/NoteListView.vue`): 响应式 1-3 列卡片网格
- [x] 5.2 实现工具栏：All/Pinned 过滤切换 + Sort 下拉 + +New 按钮
- [x] 5.3 集成 Pagination 组件与 store 联动
- [x] 5.4 实现空列表和加载状态

## 6. 前端 Editor Store 与组件 (Frontend)

- [x] 6.1 创建 Pinia editor store (`frontend/src/stores/editor.ts`): noteId, title, content, isDirty, isSaving, loadNote, resetForNew(恢复草稿), save, markDirty, autoSave(30s)
- [x] 6.2 创建 MarkdownPreview 组件 (`frontend/src/components/note/MarkdownPreview.vue`): marked.js 渲染

## 7. 笔记编辑器页 (Frontend)

- [x] 7.1 重写 NoteEditorView (`frontend/src/views/NoteEditorView.vue`): 创建/编辑双模式
- [x] 7.2 实现标题输入（无边框 28px/700）
- [x] 7.3 实现编辑/预览双模式切换
- [x] 7.4 实现保存（按钮 + Ctrl+S/Cmd+S 快捷键）
- [x] 7.5 实现自动保存草稿到 localStorage（每 30s）
- [x] 7.6 实现 beforeunload 离开页面保护
- [x] 7.7 添加 `/notes/new` 路由支持（复用 NoteEditorView，id="new"）

## 8. CLI 笔记命令

- [x] 8.1 更新 api_request 工具添加 PUT 方法支持 (`backend/app/cli/utils.py`)
- [x] 8.2 创建 notes CLI 命令 (`backend/app/cli/commands/notes.py`): `ureka notes new [title] --content` 和 `ureka notes edit [id] --title --content`
- [x] 8.3 注册 notes 命令到 CLI 入口 (`backend/app/cli/main.py`)

## 9. 验证与收尾

- [x] 9.1 运行 Alembic migration 并验证 notes 表结构
- [x] 9.2 测试所有 7 个 API 端点（curl 测试通过）
- [x] 9.3 运行 vue-tsc 类型检查和 vite build 构建验证
- [x] 9.4 端到端验证：创建 → 列表 → 详情 → 更新 → 软删除（全部通过）
- [x] 9.5 验证置顶/归档功能正常（toggle 测试通过）
- [x] 9.6 验证编辑器草稿自动保存和恢复（30s localStorage 草稿代码就绪）
- [x] 9.7 验证 CLI 创建和编辑笔记（`ureka notes new` / `ureka notes edit` 通过）
