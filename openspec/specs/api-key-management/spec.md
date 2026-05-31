# API Key Management Specification

## ADDED Requirements

### Requirement: API Key 生成
系统 SHALL 提供 `POST /api/v1/users/me/api-keys` 端点，生成格式为 `uk_<8位prefix><64位secret>` 的 API Key，SHA-256(prefix+secret) 哈希存储到 `api_keys` 表，仅创建时一次性返回完整明文 Key。

#### Scenario: 成功创建 API Key
- **WHEN** 已认证用户请求创建 API Key（可附带 name、可选的 expires_in_days）
- **THEN** 返回 201，body 含 `{"id": "...", "name": "my-key", "prefix": "uk_abc12345", "full_key": "uk_abc12345<64位secret>", "created_at": "..."}`
- **AND** 数据库中 `key_hash` = SHA-256(prefix+secret)，不存储明文

#### Scenario: 创建后无法再次获取明文
- **WHEN** 用户请求 `GET /api/v1/users/me/api-keys/{id}`
- **THEN** 返回 prefix、name、created_at、last_used_at、is_active，不返回 full_key

### Requirement: API Key 列表
系统 SHALL 提供 `GET /api/v1/users/me/api-keys` 端点，返回当前用户所有 API Key 的列表，包含 id、name、prefix（脱敏）、created_at、last_used_at、expires_at、is_active。

#### Scenario: 查看 API Key 列表
- **WHEN** 已认证用户请求列表
- **THEN** 返回 200，data 为数组，每个元素含 prefix（如 "uk_abc12345"）、不含 secret

### Requirement: API Key 吊销
系统 SHALL 提供 `DELETE /api/v1/users/me/api-keys/{id}` 端点，将指定 API Key 的 is_active 设为 false，即时失效。已吊销的 Key 不可恢复。

#### Scenario: 吊销 API Key
- **WHEN** 用户请求删除名下某 API Key
- **THEN** is_active 设为 false，返回 200
- **AND** 该 Key 后续认证请求返回 401

#### Scenario: 吊销不存在的 Key
- **WHEN** 请求删除不属于当前用户或不存在的 API Key
- **THEN** 返回 404

### Requirement: API Key 过期
系统 SHALL 支持在创建 API Key 时可选设置 `expires_in_days`，到期后认证中间件自动拒绝该 Key。到期判断基于 `expires_at` 字段与当前 UTC 时间比较。

#### Scenario: 过期 Key 被拒绝
- **WHEN** 使用已过期的 API Key 请求受保护 API
- **THEN** 返回 401 `{"code": 40103, "message": "API key expired", "data": null}`
