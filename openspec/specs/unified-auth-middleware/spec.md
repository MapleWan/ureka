# Unified Auth Middleware Specification

## ADDED Requirements

### Requirement: 统一认证入口
系统 SHALL 实现 `get_current_user()` 依赖注入函数，自动识别 `Authorization: Bearer <token>` 中的 token 类型（API Key 前缀 `uk_` → API Key 认证；其他 → JWT 认证），验证成功后返回当前 User 对象，验证失败返回 401。

#### Scenario: Bearer JWT 认证
- **WHEN** 请求头为 `Authorization: Bearer eyJ...`（非 uk_ 前缀）
- **THEN** 系统解析 JWT，验证签名和过期时间，检查 Redis 黑名单
- **AND** 验证通过后注入 User 对象到路由函数

#### Scenario: Bearer API Key 认证
- **WHEN** 请求头为 `Authorization: Bearer uk_abc12345...`
- **THEN** 系统从 `uk_` 前缀识别为 API Key，查数据库 SHA-256 比对
- **AND** 验证通过后注入 User 对象，更新 last_used_at

#### Scenario: 无认证头
- **WHEN** 请求不含 Authorization 头
- **THEN** 返回 401 `{"code": 40104, "message": "Not authenticated", "data": null}`

#### Scenario: Token 在黑名单中
- **WHEN** JWT 的 jti 在 Redis 黑名单中
- **THEN** 返回 401 `{"code": 40105, "message": "Token has been revoked", "data": null}`

### Requirement: JWT Token 生成与验证
系统 SHALL 使用 python-jose 库生成和验证 JWT。access_token payload 包含 `sub`（user_id）、`jti`（UUID，用于黑名单）、`exp`（15min）、`iat`。refresh_token payload 包含 `sub`、`jti`、`exp`（7d）、`type: "refresh"`。签名算法使用 HS256，密钥为 `SECRET_KEY`。

#### Scenario: access_token 过期
- **WHEN** access_token 的 exp 早于当前时间
- **THEN** 返回 401 `{"code": 40106, "message": "Access token expired", "data": null}`

#### Scenario: 使用 refresh_token 访问 API
- **WHEN** 在 `Authorization: Bearer` 中传入 refresh_token（type=refresh）
- **THEN** 返回 401（refresh_token 仅可访问 /auth/refresh）

### Requirement: Redis Token 黑名单
系统 SHALL 在 Redis 中维护 token 黑名单，key 格式为 `bl:<jti>`，value 为 `"revoked"`，TTL 为对应 token 的剩余有效期。登出和刷新 token 时将旧 token 加入黑名单。

#### Scenario: Redis 不可用降级
- **WHEN** Redis 连接失败
- **THEN** 系统记录 ERROR 日志，跳过黑名单检查（仅验证 JWT 签名和过期）
- **AND** 合法 token 仍然通过认证（可用性优先于绝对安全）

### Requirement: 用户偏好管理
系统 SHALL 提供 `GET /api/v1/users/me/preferences` 和 `PUT /api/v1/users/me/preferences` 读取和更新用户偏好（theme: light/dark/auto、language: zh-CN/en-US、default_ai_model、daily_discovery_enabled）。首次访问时自动创建默认偏好记录。

#### Scenario: 首次获取偏好（自动创建）
- **WHEN** 用户首次请求 GET preferences
- **THEN** 系统创建默认偏好（theme: auto, language: zh-CN）
- **AND** 返回 200 含默认值

#### Scenario: 更新主题偏好
- **WHEN** 请求 PUT preferences `{"theme": "dark"}`
- **THEN** 更新成功，返回 200
