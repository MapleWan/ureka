# Notes Storage Specification

## ADDED Requirements

### Requirement: 文件存储服务
系统 SHALL 在 `backend/app/services/file_storage.py` 实现 Markdown 文件读写服务，支持将笔记内容写入文件系统和从文件系统读取。文件路径格式为 `/data/notes/{user_id}/{note_id}.md`。

#### Scenario: 写入笔记文件
- **WHEN** 调用 `write_note_file(user_id, note_id, content)`
- **THEN** 文件 `/data/notes/{user_id}/{note_id}.md` 被创建或覆盖
- **AND** 父目录在不存在时自动创建

#### Scenario: 读取笔记文件
- **WHEN** 调用 `read_note_file(user_id, note_id)` 且文件存在
- **THEN** 返回文件内容字符串

#### Scenario: 删除笔记文件
- **WHEN** 调用 `delete_note_file(user_id, note_id)` 且文件存在
- **THEN** 文件被删除，返回 True
- **AND** 文件不存在时返回 False（不抛出异常）

### Requirement: 内容路径管理
系统 SHALL 确保笔记的 DB 记录和文件系统内容保持同步。创建笔记时同时写入 DB 和文件；更新时同时更新；软删除时删除对应文件。文件操作失败 SHALL 不阻塞 DB 操作，以 DB 为权威数据源。

#### Scenario: 创建笔记双写
- **WHEN** 通过 API 创建笔记
- **THEN** DB 中写入 notes 记录
- **AND** `/data/notes/{user_id}/{note_id}.md` 文件被创建
- **AND** 文件写入失败不影响 API 返回成功

#### Scenario: 更新笔记同步
- **WHEN** 通过 API 更新笔记内容
- **THEN** DB 中 updated_at 更新
- **AND** 对应 .md 文件内容被同步更新

#### Scenario: 文件写入失败容错
- **WHEN** 文件系统不可写（磁盘满/权限不足）
- **THEN** DB 操作仍成功
- **AND** 错误被记录到日志
- **AND** API 返回成功（不阻塞用户操作）

### Requirement: 文件系统初始化
系统 SHALL 在应用启动时确保 `/data/notes/` 目录结构存在。若目录不存在则自动创建。

#### Scenario: 首次启动
- **WHEN** FastAPI 应用启动且 `/data/notes/` 不存在
- **THEN** 自动创建 `/data/notes/` 目录
- **AND** 不抛出异常

### Requirement: 摘要与字数统计
系统 SHALL 在创建和更新笔记时自动计算 excerpt（内容前 200 字符的纯文本摘要，去除 Markdown 语法标记）和 word_count（中文按字符数，英文按空格分词数）。

#### Scenario: 纯英文内容统计
- **WHEN** 笔记内容为 "Hello World from ureka"
- **THEN** word_count 为 4

#### Scenario: 纯中文内容统计
- **WHEN** 笔记内容为 "你好世界"
- **THEN** word_count 为 4

#### Scenario: 摘要截断
- **WHEN** 内容前 250 字符的纯文本超过 200 字符
- **THEN** excerpt 为前 200 字符（在半词边界截断）+ "..."
