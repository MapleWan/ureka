# User Auth Specification

## ADDED Requirements

### Requirement: 用户注册
系统 SHALL 允许用户通过 `POST /api/v1/auth/register` 注册，提交 username（3-50字符）、email（合法邮箱）、password（最少8字符），密码经 bcrypt 哈希存储，返回 201 及用户基本信息（不含 password_hash）。

#### Scenario: 成功注册
- **WHEN** 客户端发送 `{"username": "alice", "email": "alice@example.com", "password": "secret123"}`
- **THEN** 系统创建用户，password_hash 为 bcrypt 加密值
- **AND** 返回 201 `{"code": 0, "message": "ok", "data": {"id": "...", "username": "alice", "email": "alice@example.com", "is_active": true, "created_at": "..."}}`

#### Scenario: 用户名已存在
- **WHEN** username 已被占用
- **THEN** 返回 409 `{"code": 40901, "message": "Username already taken", "data": null}`

#### Scenario: 邮箱已存在
- **WHEN** email 已被注册
- **THEN** 返回 409 `{"code": 40902, "message": "Email already registered", "data": null}`

#### Scenario: 密码过短
- **WHEN** password 少于 8 字符
- **THEN** 返回 422 校验错误

### Requirement: 用户登录
系统 SHALL 允许用户通过 `POST /api/v1/auth/login` 使用 email + password 登录，验证成功后返回 access_token（响应 body）并设置 refresh_token（httpOnly cookie），验证失败返回 401。

#### Scenario: 成功登录
- **WHEN** 客户端发送正确的 email + password
- **THEN** 返回 200，body 含 `{"access_token": "eyJ...", "token_type": "bearer"}`
- **AND** 响应头 Set-Cookie 含 `refresh_token=<token>; HttpOnly; Secure; SameSite=Lax; Path=/api/v1/auth; Max-Age=604800`

#### Scenario: 密码错误
- **WHEN** password 不正确
- **THEN** 返回 401 `{"code": 40101, "message": "Invalid email or password", "data": null}`

#### Scenario: 用户已被禁用
- **WHEN** is_active = false 的用户尝试登录
- **THEN** 返回 403 `{"code": 40301, "message": "Account is disabled", "data": null}`

### Requirement: Token 刷新
系统 SHALL 提供 `POST /api/v1/auth/refresh` 端点，读取 cookie 中的 refresh_token，验证后在 Redis 中使旧 access_token 失效，返回新的 access_token。若 refresh_token 已过期或无效，返回 401。

#### Scenario: 成功刷新
- **WHEN** 请求携带有效的 refresh_token cookie
- **THEN** 返回 200，body 含新的 access_token
- **AND** 旧的 access_token 加入 Redis 黑名单（TTL=原剩余有效期）

#### Scenario: refresh_token 过期
- **WHEN** refresh_token 已超过 7 天
- **THEN** 返回 401 `{"code": 40102, "message": "Refresh token expired", "data": null}`
- **AND** 清除 refresh_token cookie

### Requirement: 用户登出
系统 SHALL 提供 `DELETE /api/v1/auth/logout` 端点，将当前 access_token 和 refresh_token 加入 Redis 黑名单，清除 refresh_token cookie，使后续使用这些 token 的请求返回 401。

#### Scenario: 成功登出
- **WHEN** 已认证用户请求登出
- **THEN** access_token 和 refresh_token 加入 Redis 黑名单
- **AND** refresh_token cookie 被清除
- **AND** 返回 200

#### Scenario: 登出后旧 token 被拒绝
- **WHEN** 使用已登出的 access_token 请求受保护 API
- **THEN** 返回 401（token 在 Redis 黑名单中命中）

### Requirement: 用户个人信息
系统 SHALL 提供 `GET /api/v1/users/me` 返回当前用户信息，`PUT /api/v1/users/me` 修改 username/email/avatar，修改 email 需验证当前密码。

#### Scenario: 查看个人信息
- **WHEN** 已认证用户请求 `GET /api/v1/users/me`
- **THEN** 返回 200 含 id、username、email、is_active、created_at、updated_at

#### Scenario: 修改邮箱需验证密码
- **WHEN** 请求 `PUT /api/v1/users/me` 修改 email 但未提供 current_password
- **THEN** 返回 422 校验错误
