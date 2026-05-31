# Phase 2 任务清单

## 1. 认证服务层

- [ ] 1.1 创建 `backend/app/services/auth_service.py`：密码哈希（bcrypt）、JWT 生成、JWT 验证、Token 黑名单检查逻辑
- [ ] 1.2 创建 `backend/app/schemas/user.py`：RegisterRequest、LoginRequest、TokenResponse、UserResponse、UserUpdate
- [ ] 1.3 创建 `backend/app/api/v1/endpoints/auth.py`：POST /register、POST /login、POST /refresh、DELETE /logout
- [ ] 1.4 在 `backend/app/api/v1/router.py` 中注册 auth 路由（prefix="/auth", tags=["auth"]）

## 2. API Key 管理

- [ ] 2.1 创建 `backend/app/models/api_key.py`：ApiKey 模型（id, user_id, name, prefix, key_hash, is_active, last_used_at, expires_at, created_at）
- [ ] 2.2 生成 Alembic 迁移：api_keys 表
- [ ] 2.3 创建 `backend/app/services/api_key_service.py`：create_api_key（uk_ 格式 + SHA-256）、validate_api_key、revoke_api_key、list_api_keys
- [ ] 2.4 创建 `backend/app/schemas/api_key.py`：ApiKeyCreate、ApiKeyCreateResponse（含完整明文）、ApiKeyListItem（仅前缀）
- [ ] 2.5 创建 `backend/app/api/v1/endpoints/api_keys.py`：GET /users/me/api-keys、POST /users/me/api-keys、DELETE /users/me/api-keys/{id}
- [ ] 2.6 在 router.py 中注册 api_keys 路由（prefix="/users", tags=["users"]）

## 3. 统一认证中间件

- [ ] 3.1 更新 `backend/app/api/deps.py` 的 `get_current_user()`：从 throw NotImplementedError 变为真实实现
- [ ] 3.2 实现 API Key 认证分支：解析 `uk_` 前缀 → SHA-256 比对 → 返回 User
- [ ] 3.3 实现 JWT 认证分支：解析 Bearer Token → 验证签名 → 检查过期 → 检查黑名单 → 返回 User
- [ ] 3.4 实现 Redis 黑名单检查/写入逻辑（key: `bl:<jti>`，TTL 随 token 过期时间）

## 4. 用户偏好

- [ ] 4.1 创建 `backend/app/models/user_preference.py`：UserPreference 模型（user_id, theme, language, default_ai_model, daily_discovery_enabled）
- [ ] 4.2 生成 Alembic 迁移：user_preferences 表
- [ ] 4.3 创建 `backend/app/schemas/preference.py`：PreferenceResponse, PreferenceUpdate
- [ ] 4.4 创建 `backend/app/api/v1/endpoints/users.py`：GET /users/me、PUT /users/me、GET /users/me/preferences、PUT /users/me/preferences
- [ ] 4.5 在 router.py 中注册 users 路由

## 5. 前端认证页面

- [ ] 5.1 更新 `LoginView.vue`：email + password 表单、错误提示、loading 状态、注册链接
- [ ] 5.2 更新 `RegisterView.vue`：username + email + password + confirm password 表单、前端密码校验
- [ ] 5.3 创建 `stores/auth.ts`：Auth Store（user, accessToken, isAuthenticated, login, register, logout, refreshToken, fetchUser）
- [ ] 5.4 更新 `router/index.ts`：添加 beforeEach 路由守卫（未登录 → /auth/login，已登录访问 auth 页 → /notes）
- [ ] 5.5 更新 `utils/api.ts`：401 拦截器实现 Token 自动刷新 + 并发锁（isRefreshing）

## 6. CLI 配置命令

- [ ] 6.1 创建 `backend/app/cli/__init__.py`
- [ ] 6.2 创建 `backend/app/cli/main.py`：Click 入口（`ureka` 命令组，--help 输出）
- [ ] 6.3 创建 `backend/app/cli/utils.py`：读取/写入 `~/.ureka/config` 配置文件 + API 请求客户端
- [ ] 6.4 创建 `backend/app/cli/commands/setup.py`：`ureka setup` 命令（交互式提示 Server URL + API Key）
- [ ] 6.5 配置 `backend/pyproject.toml` 注册 CLI entry point：`ureka = app.cli.main:cli`
- [ ] 6.6 验证：`pip install -e . && ureka --help` 正常输出

## 7. 端到端验证

- [ ] 7.1 注册新用户 → 返回 201
- [ ] 7.2 用注册邮箱登录 → 返回 access_token + 设置 refresh_token cookie
- [ ] 7.3 用 access_token 访问 GET /users/me → 返回用户信息
- [ ] 7.4 手动等待或模拟 token 过期 → POST /auth/refresh → 获取新 access_token
- [ ] 7.5 调用 DELETE /auth/logout → 旧 token 被拒绝
- [ ] 7.6 Web UI 创建 API Key → 获取完整明文 Key
- [ ] 7.7 用 API Key（Bearer uk_xxx）访问 GET /users/me → 返回用户信息
- [ ] 7.8 前端登录页面提交 → 跳转 /notes
- [ ] 7.9 前端未登录访问 /notes → 跳转 /auth/login
- [ ] 7.10 CLI `ureka setup` 完成配置，文件写入 ~/.ureka/config
