# Tags CRUD Specification

## ADDED Requirements

### Requirement: 创建标签
系统 SHALL 提供 `POST /api/v1/tags` 端点，允许已认证用户创建标签。请求体包含 `name`（必填，1-100 字符）、`color`（必填，hex 格式如 "#3B82F6"）、`description`（可选，≤500 字符）。同一用户下标签名必须唯一。返回 201 状态码和新创建的标签对象。

#### Scenario: 成功创建标签
- **WHEN** 已认证用户发送 `POST /api/v1/tags`，body 为 `{"name": "python", "color": "#3B82F6", "description": "Python 相关笔记"}`
- **THEN** 系统返回 201，data 包含 id、name、color、description、created_at、updated_at

#### Scenario: 标签名重复
- **WHEN** 已认证用户发送 `POST /api/v1/tags`，name 与已有标签重复
- **THEN** 系统返回 409，code 为 40901，message 提示标签名已存在

#### Scenario: 未认证请求
- **WHEN** 未认证用户发送 `POST /api/v1/tags`
- **THEN** 系统返回 401

#### Scenario: 标签名验证失败
- **WHEN** 已认证用户发送 `POST /api/v1/tags`，name 为空字符串或超过 100 字符
- **THEN** 系统返回 422

### Requirement: 获取标签列表
系统 SHALL 提供 `GET /api/v1/tags` 端点，返回当前用户的所有标签列表。每个标签附带 `note_count` 字段（关联笔记数）。支持排序参数 `sort`（可选值：`name`、`created_at`、`note_count`，默认 `created_at`）。

#### Scenario: 获取标签列表
- **WHEN** 已认证用户发送 `GET /api/v1/tags`
- **THEN** 系统返回 200，data 为标签数组，每个元素含 id、name、color、description、note_count、created_at、updated_at

#### Scenario: 按笔记数排序
- **WHEN** 已认证用户发送 `GET /api/v1/tags?sort=note_count`
- **THEN** 系统返回按关联笔记数降序排列的标签列表

#### Scenario: 空标签列表
- **WHEN** 已认证用户发送 `GET /api/v1/tags` 且该用户无标签
- **THEN** 系统返回 200，data 为空数组

### Requirement: 获取标签详情
系统 SHALL 提供 `GET /api/v1/tags/{id}` 端点，返回单个标签的详细信息（含 note_count）。标签必须属于当前用户。

#### Scenario: 成功获取标签详情
- **WHEN** 已认证用户发送 `GET /api/v1/tags/{valid_id}`
- **THEN** 系统返回 200，data 包含 id、name、color、description、note_count、created_at、updated_at

#### Scenario: 标签不存在或不属于当前用户
- **WHEN** 已认证用户发送 `GET /api/v1/tags/{invalid_id}`
- **THEN** 系统返回 404

### Requirement: 更新标签
系统 SHALL 提供 `PUT /api/v1/tags/{id}` 端点，支持部分更新标签的 name、color、description。标签必须属于当前用户。更新 name 时需检查与用户已有标签的冲突。

#### Scenario: 成功更新标签
- **WHEN** 已认证用户发送 `PUT /api/v1/tags/{id}`，body 为 `{"color": "#EF4444"}`
- **THEN** 系统返回 200，data.color 为 "#EF4444"，name 保持不变

#### Scenario: 更新名称为已占用名
- **WHEN** 已认证用户发送 `PUT /api/v1/tags/{id}`，body 为 `{"name": "existing_name"}`
- **THEN** 系统返回 409

### Requirement: 删除标签
系统 SHALL 提供 `DELETE /api/v1/tags/{id}` 端点，删除标签并级联删除 note_tags 表中的所有关联记录。标签必须属于当前用户。删除成功返回 200。

#### Scenario: 成功删除标签
- **WHEN** 已认证用户发送 `DELETE /api/v1/tags/{id}`
- **THEN** 系统返回 200
- **AND** 该标签的所有 note_tags 关联记录被删除
- **AND** 笔记本身不被删除

#### Scenario: 删除不存在的标签
- **WHEN** 已认证用户发送 `DELETE /api/v1/tags/{invalid_id}`
- **THEN** 系统返回 404
