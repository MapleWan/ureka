# Phase 2 — 认证与用户系统

## Why

Phase 1 搭建了骨架，但应用没有任何访问控制——所有 API 都是开放的，前端登录/注册页面只是占位。知识库系统需要保护用户数据隔离，确保每个用户的笔记、标签、分类只能由本人访问。Phase 2 实现完整的用户认证体系：Web 端 JWT 短会话 + CLI 端 API Key 长期认证。

## What Changes

- **用户注册/登录 API**：用户名 + 邮箱 + 密码注册（bcrypt 加密），JWT access_token（15min）+ refresh_token（7d httpOnly cookie），登出后 Token 加入 Redis 黑名单失效
- **API Key 管理**：`uk_<8位prefix><64位secret>` 格式生成，SHA-256 哈希存储，仅创建时返回完整明文，支持吊销和过期
- **统一认证中间件**：优先匹配 API Key → fallback JWT，为所有 API 提供统一的 `get_current_user` 依赖注入
- **前端登录/注册页**：LoginView / RegisterView 表单，Pinia Auth Store，路由守卫（未登录跳转 /auth/login），Token 自动刷新
- **CLI 配置命令**：`ureka setup` 交互式配置 Server URL + API Key，配置写入 `~/.ureka/config`

## Capabilities

### New Capabilities

- `user-auth`: 用户注册、登录、Token 刷新、登出（bcrypt + JWT + Redis 黑名单）
- `api-key-management`: API Key 生成（uk_ 格式）、列表、吊销、过期管理
- `unified-auth-middleware`: 统一认证中间件（API Key 优先 → JWT fallback）
- `frontend-auth`: 登录/注册页面、Pinia Auth Store、路由守卫、Token 自动刷新
- `cli-setup`: CLI 入口搭建 + `ureka setup` 命令

### Modified Capabilities

_无_

## Impact

- **新增路由**：`POST /api/v1/auth/register`、`POST /api/v1/auth/login`、`POST /api/v1/auth/refresh`、`DELETE /api/v1/auth/logout`、`GET/POST/DELETE /api/v1/users/me/api-keys`、`GET/PUT /api/v1/users/me`、`GET/PUT /api/v1/users/me/preferences`
- **新增依赖**：`python-jose`、`passlib[bcrypt]`（已在 requirements.txt 中声明）
- **新增数据表**：`api_keys`（含 prefix、key_hash、expires_at）、`user_preferences`（含 theme、language、ai_model、daily_discovery_enabled）
- **现有改造**：`backend/app/api/deps.py` 的 `get_current_user()` 从占位变为真实实现；所有 API 路由注入 `get_current_user` 进行用户隔离
- **前端改造**：LoginView / RegisterView 从占位变为表单；API 客户端 401 拦截器实现 Token 自动刷新；路由守卫拒绝未登录访问
