# Attachments API Specification

## ADDED Requirements

### Requirement: 附件数据模型
系统 SHALL 在 `backend/app/models/attachment.py` 中实现 Attachment SQLAlchemy 模型，映射到 `attachments` 表。字段包含 id（UUID 主键）、user_id（外键到 users）、note_id（可空外键到 notes）、filename（存储文件名）、original_name（原始文件名）、mime_type、size（字节数）、md5_hash（十六进制字符串）、created_at。user_id 和 note_id 上创建索引。

#### Scenario: 创建附件记录
- **WHEN** 上传文件后创建 Attachment 记录
- **THEN** id 为 UUID，filename 为 `{uuid}.{ext}` 格式，original_name 为原始文件名
- **AND** md5_hash 为 32 位十六进制字符串
- **AND** note_id 可为 null（未关联笔记）

#### Scenario: 同用户重复文件去重
- **WHEN** 同一用户上传与已有附件 MD5 相同的文件
- **THEN** filename 复用已有文件路径，不重复存储文件
- **AND** 创建新的 DB 记录指向同一文件

### Requirement: 附件上传
系统 SHALL 提供 `POST /api/v1/attachments` 端点接受 multipart/form-data 文件上传。请求必需 `file` 字段（文件），可选 `note_id` query 参数关联笔记。服务端校验文件类型和大小：图片 ≤ 10MB，其他 ≤ 50MB。文件存储到 `/data/attachments/{user_id}/{uuid}.{ext}`。上传成功后返回 201 和附件元数据。

#### Scenario: 上传图片文件
- **WHEN** 已认证用户发送 `POST /api/v1/attachments` 上传 `photo.png`（size < 10MB）
- **THEN** 系统返回 201，data 包含 id、original_name、mime_type、size、note_id
- **AND** 文件存储到 `/data/attachments/{user_id}/{uuid}.png`
- **AND** md5_hash 被计算和存储

#### Scenario: 上传并关联笔记
- **WHEN** 已认证用户发送 `POST /api/v1/attachments?note_id=<note_uuid>` 上传文件
- **THEN** 系统返回 201，data.note_id 为指定笔记 ID
- **AND** 附件与笔记建立关联

#### Scenario: 上传超大文件
- **WHEN** 已认证用户发送 `POST /api/v1/attachments` 上传 15MB 图片
- **THEN** 系统返回 413（或 400），提示文件大小超限

#### Scenario: 上传不允许的文件类型
- **WHEN** 已认证用户发送 `POST /api/v1/attachments` 上传 `.exe` 文件
- **THEN** 系统返回 400，提示不支持的文件类型

#### Scenario: 未认证上传
- **WHEN** 未认证用户发送 `POST /api/v1/attachments`
- **THEN** 系统返回 401

### Requirement: 附件下载
系统 SHALL 提供 `GET /api/v1/attachments/{id}/download` 端点，返回附件的文件流和正确的 Content-Type 响应头。附件必须属于当前用户。

#### Scenario: 下载附件
- **WHEN** 已认证用户发送 `GET /api/v1/attachments/{valid_id}/download`
- **THEN** 系统返回文件流，Content-Type 为附件的 mime_type
- **AND** Content-Disposition 头包含 original_name

#### Scenario: 下载不存在的附件
- **WHEN** 已认证用户发送 `GET /api/v1/attachments/{invalid_id}/download`
- **THEN** 系统返回 404

#### Scenario: 跨用户下载
- **WHEN** 用户 A 尝试下载用户 B 的附件
- **THEN** 系统返回 404

### Requirement: 删除附件
系统 SHALL 提供 `DELETE /api/v1/attachments/{id}` 端点，删除附件 DB 记录。如果该文件没有被同一用户的其他附件记录引用，则同步删除文件系统上的文件。附件必须属于当前用户。

#### Scenario: 删除附件
- **WHEN** 已认证用户发送 `DELETE /api/v1/attachments/{valid_id}`
- **THEN** 系统返回 200
- **AND** DB 记录被删除
- **AND** 若无其他记录引用同一文件，文件被物理删除

#### Scenario: 删除被多个记录引用的附件
- **WHEN** 已认证用户上传了相同 MD5 的文件两次，删除其中一条附件记录
- **THEN** DB 记录被删除，但文件保留（因另一条记录仍引用）
- **AND** 另一条记录仍然可用

### Requirement: 按笔记查询附件列表
系统 SHALL 提供 `GET /api/v1/attachments?note_id=<uuid>` 端点，返回指定笔记关联的附件列表。也能通过 `GET /api/v1/notes/{id}/attachments` 获取。

#### Scenario: 查询笔记的附件列表
- **WHEN** 已认证用户发送 `GET /api/v1/attachments?note_id=<note_uuid>`
- **THEN** 系统返回 200，data 为附件数组
- **AND** 仅返回当前用户拥有的附件

#### Scenario: 无附件的笔记
- **WHEN** 已认证用户发送 `GET /api/v1/attachments?note_id=<note_without_attachments>`
- **THEN** 系统返回 200，data 为空数组

### Requirement: 文件存储服务扩展
系统 SHALL 扩展 `backend/app/services/file_storage.py`，新增附件文件读写函数：`write_attachment_file(user_id, filename, content_bytes)`、`read_attachment_file(user_id, filename)`、`delete_attachment_file(user_id, filename)`。附件目录为 `/data/attachments/{user_id}/`。

#### Scenario: 写入附件文件
- **WHEN** 调用 `write_attachment_file(user_id, filename, content_bytes)`
- **THEN** 文件 `/data/attachments/{user_id}/{filename}` 被创建
- **AND** 返回文件路径

#### Scenario: 删除附件文件
- **WHEN** 调用 `delete_attachment_file(user_id, filename)` 且文件存在
- **THEN** 文件被删除，返回 True
- **AND** 文件不存在时返回 False（不抛异常）

#### Scenario: 附件目录初始化
- **WHEN** FastAPI 应用启动且 `/data/attachments/` 不存在
- **THEN** 自动创建目录
