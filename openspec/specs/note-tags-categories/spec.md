# Note Tags & Categories Integration Specification

## ADDED Requirements

### Requirement: 笔记关联标签
系统 SHALL 提供 `POST /api/v1/notes/{id}/tags` 端点，允许已认证用户为笔记批量关联标签。请求体包含 `tag_ids`（UUID 数组）。重复关联同一标签应为幂等操作，不报错。笔记必须属于当前用户且未被软删除。

#### Scenario: 批量关联标签
- **WHEN** 已认证用户发送 `POST /api/v1/notes/{id}/tags`，body 为 `{"tag_ids": ["<uuid1>", "<uuid2>"]}`
- **THEN** 系统返回 200，data 包含更新后的笔记（含完整 tags 列表）
- **AND** note_tags 表中插入对应关联记录

#### Scenario: 重复关联
- **WHEN** 已认证用户发送 `POST /api/v1/notes/{id}/tags`，tag_ids 中包含已关联的标签
- **THEN** 系统跳过重复项，成功关联未关联的标签
- **AND** 返回 200

#### Scenario: 标签不属于当前用户
- **WHEN** 已认证用户发送 `POST /api/v1/notes/{id}/tags`，tag_ids 中包含其他用户的标签 ID
- **THEN** 系统返回 404，不创建任何关联

#### Scenario: 笔记不存在或已删除
- **WHEN** 已认证用户发送 `POST /api/v1/notes/{deleted_id}/tags`
- **THEN** 系统返回 404

### Requirement: 笔记取消关联标签
系统 SHALL 提供 `DELETE /api/v1/notes/{id}/tags/{tag_id}` 端点，允许已认证用户取消笔记与指定标签的关联。若未关联则返回 404。

#### Scenario: 成功取消关联
- **WHEN** 已认证用户发送 `DELETE /api/v1/notes/{id}/tags/{tag_id}` 且关联存在
- **THEN** 系统返回 200，data 包含更新后的笔记
- **AND** note_tags 表中对应记录被删除

#### Scenario: 取消不存在的关联
- **WHEN** 已认证用户发送 `DELETE /api/v1/notes/{id}/tags/{tag_id}` 且关联不存在
- **THEN** 系统返回 404

### Requirement: 按标签过滤笔记列表
系统 SHALL 支持 `GET /api/v1/notes?tag_id=xxx` 查询参数，返回包含指定标签的笔记分页列表。tag_id 过滤可与其他过滤参数（pinned、archived）组合使用。

#### Scenario: 按标签过滤
- **WHEN** 已认证用户发送 `GET /api/v1/notes?tag_id=<tag_uuid>`
- **THEN** 系统仅返回关联了该标签的笔记
- **AND** 未关联该标签的笔记不出现在结果中

#### Scenario: 标签不存在
- **WHEN** 已认证用户发送 `GET /api/v1/notes?tag_id=<nonexistent_uuid>`
- **THEN** 系统返回空列表（total=0），非 404

### Requirement: 笔记详情包含标签和分类
系统 SHALL 在笔记详情响应（`GET /api/v1/notes/{id}`）中包含 `tags` 数组（TagResponse 列表）和 `category` 字段（CategoryResponse 或 null）。笔记列表项（`GET /api/v1/notes`）中的每个笔记也 SHALL 包含 `tags` 数组和 `category` 字段。

#### Scenario: 笔记详情含标签和分类
- **WHEN** 已认证用户发送 `GET /api/v1/notes/{id}`，该笔记关联了 2 个标签和 1 个分类
- **THEN** data.tags 为含 2 个 TagResponse 对象的数组
- **AND** data.category 为 CategoryResponse 对象（含 id、name）

#### Scenario: 笔记无标签无分类
- **WHEN** 已认证用户发送 `GET /api/v1/notes/{id}`，该笔记无标签无分类
- **THEN** data.tags 为空数组
- **AND** data.category 为 null

### Requirement: 创建/更新笔记时设置标签和分类
系统 SHALL 在创建笔记（`POST /api/v1/notes`）和更新笔记（`PUT /api/v1/notes/{id}`）时支持可选字段 `tag_ids`（UUID 数组）和 `category_id`（UUID 或 null）。传入 tag_ids 时替换（而非追加）笔记的标签关联。传入 category_id=null 时清除分类关联。

#### Scenario: 创建笔记时关联标签和分类
- **WHEN** 已认证用户发送 `POST /api/v1/notes`，body 含 `{"title": "Note", "tag_ids": ["<uuid>"], "category_id": "<uuid>"}`
- **THEN** 系统返回 201，data.tags 含一个标签，data.category 为指定分类

#### Scenario: 更新笔记标签（替换模式）
- **WHEN** 已认证用户发送 `PUT /api/v1/notes/{id}`，body 含 `{"tag_ids": ["<new_uuid>"]}`
- **THEN** 笔记的标签被替换为仅 new_uuid 这一个（原有标签关联被移除）

#### Scenario: 清除分类
- **WHEN** 已认证用户发送 `PUT /api/v1/notes/{id}`，body 含 `{"category_id": null}`
- **THEN** 笔记的 category_id 被设为 null
