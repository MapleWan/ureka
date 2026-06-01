# Phase 6 实施任务清单

## 1. 数据库迁移

- [x] 1.1 创建 Alembic 迁移文件 0007，包含 `attachments` 表和 `daily_notes` 表的 DDL
- [x] 1.2 `attachments` 表字段：id(UUID PK)、user_id(FK→users, NOT NULL, INDEX)、note_id(FK→notes, nullable, INDEX)、filename(VARCHAR 500, NOT NULL)、original_name(VARCHAR 500, NOT NULL)、mime_type(VARCHAR 200, NOT NULL)、size(BIGINT, NOT NULL)、md5_hash(VARCHAR 32, NOT NULL)、created_at(TIMESTAMPTZ, server_default=now())
- [x] 1.3 `daily_notes` 表字段：id(UUID PK)、user_id(FK→users, NOT NULL, INDEX)、date(DATE, NOT NULL)、content(TEXT, default='')、mood(VARCHAR 50, nullable)、ai_summary(TEXT, nullable)、created_at/updated_at(TIMESTAMPTZ)。`(user_id, date)` 联合唯一约束
- [x] 1.4 验证迁移：`alembic upgrade head` 成功，两张表存在于数据库中

## 2. 后端数据模型

- [x] 2.1 创建 `backend/app/models/attachment.py`，实现 Attachment SQLAlchemy 模型，映射到 attachments 表，添加 user 和 note relationship
- [x] 2.2 创建 `backend/app/models/daily_note.py`，实现 DailyNote SQLAlchemy 模型，映射到 daily_notes 表，添加 user relationship
- [x] 2.3 更新 `backend/app/models/__init__.py`，导出 Attachment 和 DailyNote

## 3. 后端 Schema

- [x] 3.1 创建 `backend/app/schemas/attachment.py`：`AttachmentCreate`(file 字段由 FastAPI UploadFile 处理)、`AttachmentResponse`(id, filename, original_name, mime_type, size, note_id, created_at)、`AttachmentListResponse`
- [x] 3.2 创建 `backend/app/schemas/daily_note.py`：`DailyNoteCreate`(content 可选默认 "", mood 可选)、`DailyNoteUpdate`(content 和 mood 均可选)、`DailyNoteResponse`(id, date, content, mood, ai_summary, created_at, updated_at)、`CalendarResponse`(dates: list[str])
- [x] 3.3 更新 `backend/app/schemas/__init__.py`，导出新增 Schema 类

## 4. 文件存储服务扩展

- [x] 4.1 在 `backend/app/services/file_storage.py` 中新增常量 `ATTACHMENTS_DATA_DIR`（/data/attachments）
- [x] 4.2 实现 `write_attachment_file(user_id, filename, content: bytes) -> Path`，写入 `/data/attachments/{user_id}/{filename}`，自动创建父目录
- [x] 4.3 实现 `read_attachment_file(user_id, filename) -> bytes | None`，读取二进制内容
- [x] 4.4 实现 `delete_attachment_file(user_id, filename) -> bool`，删除文件，文件不存在返回 False 不抛异常
- [x] 4.5 实现 `init_attachments_storage()` 并在 FastAPI startup 事件中调用

## 5. 后端服务层

- [x] 5.1 创建 `backend/app/services/attachment_service.py`：实现 `upload_attachment(user_id, file: UploadFile, note_id=None)` 含 MD5 哈希计算、文件类型校验（image/ 允许的所有类型 + application/pdf + text/plain）、大小校验（图片 ≤10MB 其他 ≤50MB）、同用户 MD5 去重检查、写入文件和创建 DB 记录
- [x] 5.2 实现 `get_attachment(attachment_id, user_id)` 获取单个附件（含用户校验）
- [x] 5.3 实现 `list_attachments(user_id, note_id=None)` 列表查询
- [x] 5.4 实现 `delete_attachment(attachment_id, user_id)` 删除记录，检查是否有同文件其他记录，无则删除物理文件
- [x] 5.5 实现 `get_attachment_download_path(attachment_id, user_id)` 返回文件路径用于下载
- [x] 5.6 创建 `backend/app/services/daily_service.py`：实现 `get_daily_note(user_id, date)` 按日期查询
- [x] 5.7 实现 `upsert_daily_note(user_id, date, content, mood)` 存在则更新、不存在则创建（upsert 语义）
- [x] 5.8 实现 `get_calendar_dates(user_id, year, month)` 返回当月有笔记的日期列表

## 6. 后端 API 端点

- [x] 6.1 创建 `backend/app/api/v1/endpoints/attachments.py`：实现 `POST /api/v1/attachments`（接收 UploadFile + 可选 note_id query param，返回 AttachmentResponse，201）
- [x] 6.2 实现 `GET /api/v1/attachments/{id}/download`（返回 FileResponse，正确 Content-Type 和 Content-Disposition）
- [x] 6.3 实现 `DELETE /api/v1/attachments/{id}`（删除附件，200）
- [x] 6.4 实现 `GET /api/v1/attachments?note_id=xxx`（按笔记查询附件列表）
- [x] 6.5 在 notes 端点中附加 `GET /api/v1/notes/{note_id}/attachments`（委托到 attachments 端点的列表逻辑）
- [x] 6.6 创建 `backend/app/api/v1/endpoints/daily.py`：实现 `GET /api/v1/daily?date=YYYY-MM-DD`（返回每日笔记或 404）
- [x] 6.7 实现 `PUT /api/v1/daily?date=YYYY-MM-DD`（upsert，200，body 为 DailyNoteCreate/Update）
- [x] 6.8 实现 `GET /api/v1/daily/calendar?month=YYYY-MM`（返回 CalendarResponse）
- [x] 6.9 更新 `backend/app/api/v1/router.py`，注册 attachments 和 daily 路由

## 7. 前端类型对齐

- [x] 7.1 审查 `frontend/src/types/index.ts` 中的 Attachment 和 DailyNote 接口，与后端 Schema 对齐
- [x] 7.2 确认 Attachment 接口包含 md5_hash 字段（如前端需要展示去重信息）
- [x] 7.3 确认 DailyNote 接口的字段与 DailyNoteResponse 匹配

## 8. 前端 Stores

- [x] 8.1 创建 `frontend/src/stores/attachments.ts`：实现 `useAttachmentsStore`，包含 `currentAttachments`、`isUploading`、`error` 状态，`uploadFile(file: File, noteId?: string)`、`fetchAttachments(noteId: string)`、`deleteAttachment(id: string)` 操作
- [x] 8.2 创建 `frontend/src/stores/dailyNotes.ts`：实现 `useDailyNotesStore`，包含 `currentDate`、`currentNote`、`calendarDates`、`isLoading`、`isDirty` 状态，`loadNote(date)`、`saveNote(content, mood)`、`fetchCalendar(month)`、`navigateTo(date)` 操作
- [x] 8.3 在 editor store 中集成 attachments store（加载笔记时同时加载附件列表）

## 9. 编辑器附件集成

- [x] 9.1 在 `NoteEditorView.vue` 的编辑区 textarea 上添加 drop 事件监听：检测拖拽文件 → 调用 attachmentsStore.uploadFile() → 插入 Markdown 图片语法
- [x] 9.2 在编辑区 textarea 上添加 paste 事件监听：检测剪贴板图片 → 上传 → 插入 Markdown 图片语法（文本粘贴行为不变）
- [x] 9.3 创建 `frontend/src/components/note/AttachmentList.vue`：右侧面板附件列表组件，展示文件图标、原始名、大小、下载/删除按钮，空状态
- [x] 9.4 将 AttachmentList 集成到 NoteEditorView 右侧面板的附件区域（替换占位符）

## 10. 每日笔记页面

- [x] 10.1 创建 `frontend/src/components/daily/DateNavigator.vue`：日期导航栏（← 前一天 | 日期 | 后一天 → | 今天按钮），底部当月日历网格（高亮当前日期、圆点标记有笔记的日期）
- [x] 10.2 创建 `frontend/src/components/daily/MoodSelector.vue`：心情选择器，6 个 emoji 按钮（😊 😐 😢 🎉 😴 😰），单选（可取消），选中状态有视觉高亮
- [x] 10.3 实现 `frontend/src/views/DailyNoteView.vue`：从 route params 获取日期（无则为今天），集成 DateNavigator + 编辑器（复用编辑/预览模式） + MoodSelector + AI 摘要占位区 + 保存按钮
- [x] 10.4 支持 Ctrl+S/Cmd+S 保存每日笔记
- [x] 10.5 日期变化时（通过 DateNavigator 或路由变化）重新加载对应日期的笔记

## 11. CLI 每日笔记命令

- [x] 11.1 创建 `backend/app/cli/commands/daily.py`：实现 `ureka daily [date]` 命令（缺省今天），获取并显示每日笔记内容（rich 格式化）
- [x] 11.2 实现 `--edit` 选项：打开 `$EDITOR` 编辑笔记内容后保存
- [x] 11.3 实现 `--content` 和 `--mood` 选项：直接设置内容和心情（无需交互）
- [x] 11.4 在 `backend/app/cli/main.py` 中注册 daily 命令组

## 12. 集成验证

- [x] 12.1 启动前后端服务，验证附件上传、下载、删除全流程
- [x] 12.2 验证编辑器拖拽图片和粘贴图片上传功能正常
- [x] 12.3 验证每日笔记按日期创建、编辑、切换日期全流程
- [x] 12.4 验证 CLI `ureka daily` 命令可用
- [x] 12.5 按开发计划 Phase 6 验收清单完成自查
