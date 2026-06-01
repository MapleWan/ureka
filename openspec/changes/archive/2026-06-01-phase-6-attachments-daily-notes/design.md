# Phase 6 技术设计：附件与每日笔记

## Context

当前系统已实现笔记 CRUD、标签分类和全文搜索。Phase 6 在此基础上添加两大功能：

1. **附件系统**：允许用户上传文件（主要为图片）并在编辑器中通过拖拽/粘贴插入。附件以文件形式存储于本地文件系统，元数据记录在 PostgreSQL。
2. **每日笔记**：按日期组织的日记，每个用户每天唯一一条。支持日期导航、心情标记、AI 摘要占位。

现有技术基础：
- `file_storage.py` 已实现笔记 Markdown 文件的本地读写（`/data/notes/{user_id}/{note_id}.md`）
- FastAPI 已集成异步数据库会话和统一认证中间件
- 统一 API 响应格式 `{code, message, data}`
- 前端已定义 `Attachment` 和 `DailyNote` TypeScript 类型骨架
- 前端路由 `/daily` 和 `/daily/:date` 已配置但为骨架屏
- 编辑器（NoteEditorView）已有右侧面板布局（标签选择器 + 分类选择器 + 附件列表占位 + 反向链接占位 + AI 占位）

## Goals / Non-Goals

**Goals:**
- 实现附件上传（图片/文档），支持拖拽和粘贴图片自动插入编辑器
- 实现附件下载和删除，MD5 哈希去重
- 实现每日笔记按日期 CRUD，月度有笔记日期查询
- 前端每日笔记页面完整实现（日期导航、编辑器、心情选择器）
- CLI `ureka daily` 命令
- 编辑器右侧面板附件列表展示

**Non-Goals:**
- 不实现对象存储（S3/MinIO）—— 留待 Phase 9 评估
- 不实现附件在线预览（仅下载）
- 不实现每日笔记的 AI 摘要生成 —— Phase 8 功能
- 不实现反向链接（NoteLink）—— 留待后续阶段
- 不实现导入管理页面

## Decisions

### 1. 附件存储策略

**选择：本地文件系统 + DB 元数据（与笔记文件存储模式一致）**

文件路径：`/data/attachments/{user_id}/{uuid}.{ext}`

理由：
- 与现有 `file_storage.py` 架构一致，无需引入新的存储系统
- 单人/小团队场景本地存储足够，无需 S3/MinIO 复杂度
- 文件按 user_id 分目录，便于用户数据隔离和备份
- UUID 作为文件名避免冲突和路径遍历

备选方案：仅在 DB 中存储 base64 —— 拒绝，因大文件会严重拖慢 DB 性能。

### 2. MD5 去重设计

**选择：上传时计算 MD5，查询同用户是否已有相同哈希的附件，若有则复用已有文件路径（仅创建新 DB 记录指向同一文件）**

理由：
- 避免同一用户重复上传相同文件浪费磁盘
- 去重仅在用户范围内，数据隔离仍然有效
- MD5 碰撞概率极低，在去重场景可接受

备选方案：基于 SHA-256 去重 —— 更安全但 MD5 足够，且计算更快。

### 3. 附件-笔记关联

**选择：附件的 note_id 可为 NULL**

- 上传时 note_id 可选：若在编辑器上下文上传则关联当前笔记，否则为孤立附件
- 删除笔记时不级联删除附件（仅解除关联或保留，因为可能有其他笔记引用同一文件）
- 未来可考虑多对多关联，但 Phase 6 保持简单的一对多（一个附件关联一个笔记）

### 4. 每日笔记模型设计

**选择：`daily_notes` 表，`(user_id, date)` 联合唯一约束**

- date 字段为 `DATE` 类型（不含时间），每个用户每天只有一条
- content 存储 Markdown，不在文件系统额外落盘（每日笔记通常较短，且日期本身是天然索引）
- mood 字段存储心情标签字符串（如 "happy", "sad", "neutral" 等）
- ai_summary 字段预留给 Phase 8
- API 使用 date 参数读取，不存在时自动创建（遵循"懒创建"模式）

备选方案：复用 notes 表 + 特殊标记 —— 拒绝，因每日笔记交互模式差异大（日期导航、mood、月度概览），独立表更清晰。

### 5. 附件上传 API 设计

**选择：`POST /api/v1/attachments`（multipart/form-data）+ `GET /api/v1/attachments/{id}/download`（文件流下载）**

- 上传使用 multipart/form-data（标准文件上传协议）
- 可选 query 参数 `note_id` 关联笔记
- 下载返回原始文件流 + 正确 Content-Type
- 上传大小限制：图片 ≤ 10MB，其他 ≤ 50MB（后端校验）
- 允许的 MIME 类型：`image/*`, `application/pdf`, `text/plain`, `application/zip` 等

### 6. 每日笔记 API 设计

**选择：`GET/PUT /api/v1/daily?date=YYYY-MM-DD` + `GET /api/v1/daily/calendar?month=YYYY-MM`**

- 按日期读写：GET 不存在时返回 404（前端可据此判断是否需要创建），PUT 不存在时自动创建（upsert 语义）
- 日历端点返回某月有笔记的日期列表（简化版月度指示器数据）
- 所有端点按当前用户隔离

### 7. 编辑器附件集成

**选择：扩展 NoteEditorView，利用现有右侧面板的附件区**

- 拖拽上传：监听 drop 事件，自动上传文件并插入 Markdown 图片语法 `![](url)`
- 粘贴上传：监听 paste 事件，检测 `clipboardData.files` 中有图片时自动上传并插入
- 附件列表：在右侧面板展示当前笔记关联的附件，支持下载和删除
- 新增 `AttachmentsStore`（Pinia）管理附件状态

### 8. CLI 每日笔记命令

**选择：`ureka daily [date]`（不传日期默认今天）**

- 命令从 API 获取每日笔记内容，通过 `$EDITOR` 编辑后保存
- 遵循已有 CLI 命令模式（`ureka notes new/edit` 的风格）

### 9. 迁移策略

**选择：单个迁移文件（0007）同时创建 attachments 和 daily_notes 两张表**

理由：两者同属 Phase 6 功能，无相互依赖，合并为单次迁移减少版本碎片。

## Risks / Trade-offs

- **[文件系统存储不可跨实例共享]** → 单机部署场景无影响；多机部署时需评估 MinIO/S3 迁移（Phase 9）。当前阶段文件备份通过 tar 打包实现。
- **[大文件上传可能阻塞 API worker]** → 设置合理的大小限制；未来可改为流式上传或异步处理。
- **[MD5 碰撞概率]** → 实际碰撞概率极低（2^128 空间）；仅在用户范围内去重，不依赖全局唯一。
- **[每日笔记懒创建 vs 显式创建]** → 懒创建简化 API 但可能产生空记录；前端应在用户主动输入后才触发保存。
