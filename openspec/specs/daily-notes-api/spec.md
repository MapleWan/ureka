# Daily Notes API Specification

## ADDED Requirements

### Requirement: 每日笔记数据模型
系统 SHALL 在 `backend/app/models/daily_note.py` 中实现 DailyNote SQLAlchemy 模型，映射到 `daily_notes` 表。字段包含 id（UUID 主键）、user_id（外键到 users）、date（DATE 类型）、content（Markdown 文本）、mood（可空字符串）、ai_summary（可空文本）、created_at、updated_at。`(user_id, date)` 上创建联合唯一约束，确保每个用户每天唯一一条。

#### Scenario: 创建每日笔记
- **WHEN** 用户首次为某日期保存每日笔记
- **THEN** daily_notes 表新增一条记录
- **AND** user_id + date 组合唯一

#### Scenario: 同日期重复创建
- **WHEN** 尝试为已有笔记的同一用户同日期再创建记录
- **THEN** 数据库抛出唯一约束冲突
- **AND** API 层用 upsert 逻辑处理

### Requirement: 按日期获取或创建每日笔记
系统 SHALL 提供 `GET /api/v1/daily?date=YYYY-MM-DD` 端点返回指定日期的每日笔记。如果不存在则返回 404（前端据此判断是否需要创建）。同时提供 `PUT /api/v1/daily?date=YYYY-MM-DD` 端点，执行 upsert（存在则更新，不存在则创建）。所有操作按当前用户隔离。

#### Scenario: 获取已有每日笔记
- **WHEN** 已认证用户发送 `GET /api/v1/daily?date=2026-06-01`，该日期已有笔记
- **THEN** 系统返回 200，data 包含 id、date、content、mood、ai_summary、created_at、updated_at

#### Scenario: 获取不存在的每日笔记
- **WHEN** 已认证用户发送 `GET /api/v1/daily?date=2026-06-01`，该日期无笔记
- **THEN** 系统返回 404

#### Scenario: 通过 PUT 创建每日笔记
- **WHEN** 已认证用户发送 `PUT /api/v1/daily?date=2026-06-01`，body 为 `{"content": "# Today's Journal", "mood": "happy"}`
- **THEN** 系统返回 200（或 201），data.date 为 "2026-06-01"，content 和 mood 正确存储

#### Scenario: 通过 PUT 更新每日笔记
- **WHEN** 已认证用户发送 `PUT /api/v1/daily?date=2026-06-01`，该日期已有笔记，body 为 `{"content": "Updated content"}`
- **THEN** 系统返回 200，data.content 为 "Updated content"
- **AND** data.updated_at 更新

#### Scenario: 未认证请求
- **WHEN** 未认证用户发送 `GET /api/v1/daily?date=2026-06-01`
- **THEN** 系统返回 401

#### Scenario: 日期格式错误
- **WHEN** 已认证用户发送 `GET /api/v1/daily?date=invalid-date`
- **THEN** 系统返回 400（或 422），提示日期格式应为 YYYY-MM-DD

### Requirement: 月度每日笔记列表
系统 SHALL 提供 `GET /api/v1/daily/calendar?month=YYYY-MM` 端点，返回指定月份中有每日笔记的日期列表（仅日期，不含内容），用于前端月度日历指示器。

#### Scenario: 查询月度有笔记的日期
- **WHEN** 已认证用户发送 `GET /api/v1/daily/calendar?month=2026-06`
- **THEN** 系统返回 200，data 为日期字符串数组，如 `["2026-06-01", "2026-06-03", "2026-06-15"]`
- **AND** 仅返回当前用户的笔记日期
- **AND** 按日期升序排列

#### Scenario: 查询无笔记的月份
- **WHEN** 已认证用户发送 `GET /api/v1/daily/calendar?month=2026-01`，该月无笔记
- **THEN** 系统返回 200，data 为空数组 `[]`

### Requirement: 每日笔记 Schema
系统 SHALL 实现 DailyNote Schema：`DailyNoteCreate`（可选 content 和 mood）、`DailyNoteUpdate`（可选 content 和 mood）、`DailyNoteResponse`（含所有字段）、`CalendarResponse`（日期字符串数组）。

#### Scenario: 创建时的默认值
- **WHEN** `DailyNoteCreate` 实例化时未提供 content
- **THEN** content 默认值为空字符串 ""

#### Scenario: 响应包含时间戳
- **WHEN** `DailyNoteResponse` 从模型序列化
- **THEN** created_at 和 updated_at 为 ISO 格式时间字符串
