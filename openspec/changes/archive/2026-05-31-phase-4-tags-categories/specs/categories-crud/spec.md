# Categories CRUD Specification

## ADDED Requirements

### Requirement: 创建分类
系统 SHALL 提供 `POST /api/v1/categories` 端点，允许已认证用户创建分类。请求体包含 `name`（必填，1-200 字符）、`parent_id`（可选，指定父分类）、`sort_order`（可选，默认 0）。同一父分类下分类名必须唯一。返回 201 状态码和新创建的分类对象。

#### Scenario: 创建顶级分类
- **WHEN** 已认证用户发送 `POST /api/v1/categories`，body 为 `{"name": "技术笔记"}`
- **THEN** 系统返回 201，data 包含 id、name、parent_id=null、sort_order=0、created_at、updated_at

#### Scenario: 创建子分类
- **WHEN** 已认证用户发送 `POST /api/v1/categories`，body 为 `{"name": "Python", "parent_id": "<parent_uuid>"}`
- **THEN** 系统返回 201，data.parent_id 为指定值
- **AND** 子分类归属于指定父分类

#### Scenario: 父分类不存在
- **WHEN** 已认证用户发送 `POST /api/v1/categories`，body 为 `{"parent_id": "<nonexistent_uuid>"}`
- **THEN** 系统返回 404，message 提示父分类不存在

#### Scenario: 同级分类名重复
- **WHEN** 已认证用户发送 `POST /api/v1/categories`，name 与同父级下已有分类重名
- **THEN** 系统返回 409

#### Scenario: 未认证请求
- **WHEN** 未认证用户发送 `POST /api/v1/categories`
- **THEN** 系统返回 401

### Requirement: 获取分类树
系统 SHALL 提供 `GET /api/v1/categories` 端点，返回当前用户的完整分类树（递归嵌套结构）。每个节点包含 `children` 数组，子节点按 `sort_order` 升序排列。当无分类时返回空数组。

#### Scenario: 获取分类树
- **WHEN** 已认证用户发送 `GET /api/v1/categories`
- **THEN** 系统返回 200，data 为树形数组，每个顶级节点含 id、name、parent_id、sort_order、children（递归结构）、created_at、updated_at
- **AND** 子节点按 sort_order 升序排列

#### Scenario: 空分类树
- **WHEN** 已认证用户发送 `GET /api/v1/categories` 且该用户无分类
- **THEN** 系统返回 200，data 为空数组

### Requirement: 获取分类详情
系统 SHALL 提供 `GET /api/v1/categories/{id}` 端点，返回单个分类的详细信息（含直接子分类列表）。分类必须属于当前用户。

#### Scenario: 成功获取分类详情
- **WHEN** 已认证用户发送 `GET /api/v1/categories/{valid_id}`
- **THEN** 系统返回 200，data 包含 id、name、parent_id、sort_order、children（直接子分类数组）、created_at、updated_at

#### Scenario: 分类不存在
- **WHEN** 已认证用户发送 `GET /api/v1/categories/{invalid_id}`
- **THEN** 系统返回 404

### Requirement: 更新分类
系统 SHALL 提供 `PUT /api/v1/categories/{id}` 端点，支持部分更新分类的 name、parent_id、sort_order。分类必须属于当前用户。parent_id 不能设为分类自身或其子孙节点（防止循环引用）。

#### Scenario: 更新分类名称
- **WHEN** 已认证用户发送 `PUT /api/v1/categories/{id}`，body 为 `{"name": "后端开发"}`
- **THEN** 系统返回 200，data.name 为 "后端开发"

#### Scenario: 移动分类到新父级
- **WHEN** 已认证用户发送 `PUT /api/v1/categories/{id}`，body 为 `{"parent_id": "<new_parent_uuid>"}`
- **THEN** 系统返回 200，data.parent_id 为新值
- **AND** 新父级必须存在且属于当前用户

#### Scenario: 防止循环引用
- **WHEN** 已认证用户尝试将分类的 parent_id 设为其自身或其子孙节点
- **THEN** 系统返回 400，提示循环引用

### Requirement: 删除分类
系统 SHALL 提供 `DELETE /api/v1/categories/{id}` 端点，删除分类。若分类有子分类，拒绝删除并返回 400。删除后，关联到该分类的笔记的 category_id 被设为 NULL。分类必须属于当前用户。

#### Scenario: 成功删除无子分类的分类
- **WHEN** 已认证用户发送 `DELETE /api/v1/categories/{leaf_id}`
- **THEN** 系统返回 200
- **AND** 关联笔记的 category_id 被设为 NULL（ON DELETE SET NULL）

#### Scenario: 拒绝删除有子分类的分类
- **WHEN** 已认证用户发送 `DELETE /api/v1/categories/{parent_id}` 且该分类有子分类
- **THEN** 系统返回 400，message 提示需先删除子分类
