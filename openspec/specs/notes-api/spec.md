# Notes API Specification

## Requirements

### Requirement: 创建笔记
系统 SHALL 提供 `POST /api/v1/notes` 端点，允许已认证用户创建新笔记。请求体包含 `title`（默认 "Untitled"）、`content`（默认空字符串）、可选的 `tag_ids`（UUID 数组，用于替换笔记的标签关联）和可选的 `category_id`（UUID 或 null，指定笔记归属分类）。服务端自动生成 `excerpt`（内容前 200 字符的纯文本摘要）和 `word_count`（字数统计）。返回 201 状态码和新创建的笔记对象（含 tags 和 category）。

#### Scenario: 成功创建笔记
- **WHEN** 已认证用户发送 `POST /api/v1/notes`，body 包含 `{"title": "My Note", "content": "# Hello World"}`
- **THEN** 系统返回 201，data 包含 id、title、content、excerpt、word_count、is_pinned=false、is_archived=false、tags=[]、category=null、created_at、updated_at
- **AND** excerpt 为 "Hello World"（去除 # 后）
- **AND** word_count 为 2

#### Scenario: 创建笔记并关联标签和分类
- **WHEN** 已认证用户发送 `POST /api/v1/notes`，body 包含 `{"title": "Note", "tag_ids": ["<uuid1>"], "category_id": "<uuid2>"}`
- **THEN** 系统返回 201，data.tags 含 1 个 TagResponse，data.category 不为 null

#### Scenario: 创建无标题笔记
- **WHEN** 已认证用户发送 `POST /api/v1/notes`，body 为 `{}`
- **THEN** 系统返回 201，data.title 为 "Untitled"

#### Scenario: 未认证请求
- **WHEN** 未认证用户发送 `POST /api/v1/notes`
- **THEN** 系统返回 401

### Requirement: 获取笔记列表
系统 SHALL 提供 `GET /api/v1/notes` 端点，返回当前用户的笔记分页列表。列表项不包含 content 字段，但 SHALL 包含 `tags` 数组和 `category` 字段。支持分页（page、page_size）、排序（sort）、过滤（pinned、archived、tag_id）。默认排序为置顶优先 + 最近更新。

#### Scenario: 默认列表
- **WHEN** 已认证用户发送 `GET /api/v1/notes`
- **THEN** 系统返回 `{"code": 0, "data": {"items": [...], "total": N, "page": 1, "page_size": 20}}`
- **AND** items 中每个笔记不包含 content 字段
- **AND** items 中每个笔记包含 tags 数组和 category 字段
- **AND** 置顶笔记排在最前
- **AND** 软删除的笔记不出现在列表中

#### Scenario: 按标签过滤
- **WHEN** 已认证用户发送 `GET /api/v1/notes?tag_id=<tag_uuid>`
- **THEN** 系统仅返回关联了该标签的笔记

#### Scenario: 分页查询
- **WHEN** 已认证用户发送 `GET /api/v1/notes?page=2&page_size=10`
- **THEN** 系统返回第 2 页的 10 条笔记，total 为总数

#### Scenario: 只查看置顶笔记
- **WHEN** 已认证用户发送 `GET /api/v1/notes?pinned=pinned`
- **THEN** 系统仅返回 is_pinned=true 的笔记

#### Scenario: 按创建时间排序
- **WHEN** 已认证用户发送 `GET /api/v1/notes?sort=created_at`
- **THEN** 系统按 created_at 升序排列，置顶笔记仍优先

### Requirement: 获取笔记详情
系统 SHALL 提供 `GET /api/v1/notes/{id}` 端点，返回单个笔记的完整信息（含 content）。响应 SHALL 包含 `tags` 数组（每个元素含 id、name、color）和 `category` 字段（含 id、name，或 null）。笔记必须属于当前用户且未被软删除。

#### Scenario: 成功获取详情
- **WHEN** 已认证用户发送 `GET /api/v1/notes/{valid_id}`
- **THEN** 系统返回 200，data 包含 id、title、content、excerpt、word_count、is_pinned、is_archived、tags（数组）、category（对象或 null）、created_at、updated_at

#### Scenario: 笔记不存在
- **WHEN** 已认证用户发送 `GET /api/v1/notes/{nonexistent_id}`
- **THEN** 系统返回 404，code 为 40401

#### Scenario: 跨用户访问
- **WHEN** 用户 A 尝试访问用户 B 的笔记
- **THEN** 系统返回 404（不泄露笔记存在性）

### Requirement: 更新笔记
系统 SHALL 提供 `PUT /api/v1/notes/{id}` 端点，支持部分更新笔记的 title、content、tag_ids（可选，传入时替换标签关联）和 category_id（可选，传入时更新分类关联）。更新 title/content 时自动重新计算 excerpt 和 word_count。笔记必须属于当前用户且未被软删除。

#### Scenario: 更新标题
- **WHEN** 已认证用户发送 `PUT /api/v1/notes/{id}`，body 为 `{"title": "New Title"}`
- **THEN** 系统返回 200，data.title 为 "New Title"，content 保持不变

#### Scenario: 更新内容
- **WHEN** 已认证用户发送 `PUT /api/v1/notes/{id}`，body 为 `{"content": "Updated content"}`
- **THEN** 系统返回 200，excerpt 和 word_count 按新内容重新计算

#### Scenario: 更新标签和分类
- **WHEN** 已认证用户发送 `PUT /api/v1/notes/{id}`，body 为 `{"tag_ids": ["<uuid>"], "category_id": "<uuid>"}`
- **THEN** 系统返回 200，data.tags 和 data.category 反映更新后的关联

#### Scenario: 更新不存在笔记
- **WHEN** 已认证用户发送 `PUT /api/v1/notes/{nonexistent_id}`
- **THEN** 系统返回 404

### Requirement: 软删除笔记
系统 SHALL 提供 `DELETE /api/v1/notes/{id}` 端点，将笔记的 deleted_at 设为当前时间（软删除），而非物理删除。笔记必须属于当前用户且未被软删除。

#### Scenario: 软删除笔记
- **WHEN** 已认证用户发送 `DELETE /api/v1/notes/{id}`
- **THEN** 系统返回 200
- **AND** 该笔记不再出现在 GET /api/v1/notes 列表中
- **AND** 数据库记录仍存在，deleted_at 非空

#### Scenario: 重复删除
- **WHEN** 已认证用户发送 `DELETE /api/v1/notes/{already_deleted_id}`
- **THEN** 系统返回 404

### Requirement: 置顶切换
系统 SHALL 提供 `POST /api/v1/notes/{id}/pin` 端点，切换笔记的 is_pinned 状态（true→false, false→true）。笔记必须属于当前用户且未被软删除。

#### Scenario: 置顶笔记
- **WHEN** 已认证用户发送 `POST /api/v1/notes/{id}/pin`（当前 is_pinned=false）
- **THEN** 系统返回 200，data.is_pinned 为 true

#### Scenario: 取消置顶
- **WHEN** 已认证用户发送 `POST /api/v1/notes/{id}/pin`（当前 is_pinned=true）
- **THEN** 系统返回 200，data.is_pinned 为 false

### Requirement: 归档切换
系统 SHALL 提供 `POST /api/v1/notes/{id}/archive` 端点，切换笔记的 is_archived 状态。笔记必须属于当前用户且未被软删除。

#### Scenario: 归档笔记
- **WHEN** 已认证用户发送 `POST /api/v1/notes/{id}/archive`（当前 is_archived=false）
- **THEN** 系统返回 200，data.is_archived 为 true

#### Scenario: 取消归档
- **WHEN** 已认证用户发送 `POST /api/v1/notes/{id}/archive`（当前 is_archived=true）
- **THEN** 系统返回 200，data.is_archived 为 false
