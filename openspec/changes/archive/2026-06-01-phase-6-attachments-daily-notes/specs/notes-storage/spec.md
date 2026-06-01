# Notes Storage Specification (Delta)

## ADDED Requirements

### Requirement: 附件文件存储
系统 SHALL 在 `backend/app/services/file_storage.py` 中新增附件文件读写函数。附件存储路径为 `/data/attachments/{user_id}/{uuid}.{ext}`，使用 UUID 作为文件名以避免冲突和路径遍历。支持写入二进制内容、读取二进制内容和删除文件。

#### Scenario: 写入附件文件
- **WHEN** 调用 `write_attachment_file(user_id, filename, content: bytes)`
- **THEN** 文件 `/data/attachments/{user_id}/{filename}` 被创建
- **AND** 父目录在不存在时自动创建
- **AND** 返回文件完整路径

#### Scenario: 读取附件文件
- **WHEN** 调用 `read_attachment_file(user_id, filename)` 且文件存在
- **THEN** 返回文件二进制内容（bytes）

#### Scenario: 读取不存在的附件
- **WHEN** 调用 `read_attachment_file(user_id, filename)` 且文件不存在
- **THEN** 返回 None

#### Scenario: 删除附件文件
- **WHEN** 调用 `delete_attachment_file(user_id, filename)` 且文件存在
- **THEN** 文件被删除，返回 True
- **AND** 文件不存在时返回 False（不抛出异常）

### Requirement: 附件目录初始化
系统 SHALL 在应用启动时确保 `/data/attachments/` 目录结构存在。若目录不存在则自动创建。

#### Scenario: 首次启动
- **WHEN** FastAPI 应用启动且 `/data/attachments/` 不存在
- **THEN** 自动创建 `/data/attachments/` 目录
- **AND** 不抛出异常

### Requirement: MD5 哈希去重
系统 SHALL 在附件上传时计算文件的 MD5 哈希值，对同一用户检查是否已有相同哈希的附件记录。若存在则复用已有文件路径，仅新建 DB 记录指向同一文件。

#### Scenario: 重复文件去重
- **WHEN** 用户上传与已有附件 MD5 完全相同的文件
- **THEN** 新附件记录复用已有文件的 storage_path
- **AND** 不重复写入文件系统
- **AND** 新 DB 记录的 filename 指向相同文件路径

#### Scenario: 不同用户相同文件
- **WHEN** 用户 B 上传与用户 A 已有附件 MD5 相同的文件
- **THEN** 正常写入文件到用户 B 的目录
- **AND** 不跨用户共享文件（数据隔离）
