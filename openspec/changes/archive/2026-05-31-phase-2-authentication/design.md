# Phase 2 技术设计

## Context

Phase 1 搭建了没有访问控制的应用骨架——`get_current_user()` 是 throw NotImplementedError 的占位实现，所有 API 对匿名请求开放。Phase 2 需要实现完整的双通道认证体系：Web 端（JWT 短会话）+ CLI/第三方（API Key 长期认证），为 Phase 3 笔记系统的用户数据隔离奠定基础。

现有基础设施：
- `users` 表已创建（UUID PK, username, email, password_hash, is_active, timestamps）
- `passlib[bcrypt]` + `python-jose` 已在 requirements.txt 中声明
- Redis 7 已运行（用于 Token 黑名单）
- 前端 Auth Store + API 客户端占位已预留接口

## Goals / Non-Goals

**Goals:**
- 用户可注册（用户名+邮箱+密码）、登录、登出
- JWT access_token 15min 过期 + refresh_token 7d httpOnly cookie 自动刷新
- 登出后双 token 加入 Redis 黑名单（TTL 跟随过期时间）
- API Key 生成格式 `uk_<8位prefix><64位secret>`，SHA-256 哈希存储
- 统一认证中间件 `get_current_user` 同时支持 API Key 和 JWT
- 前端 Auth Store 管理登录态，路由守卫控制访问，Token 自动刷新无感知
- CLI `ureka setup` 交互式配置

**Non-Goals:**
- 不实现 OAuth 第三方登录
- 不实现邮箱验证 / 密码重置（Phase 3+）
- 不实现多因素认证
- 不实现用户角色/权限系统（仅 owner 隔离）
- CLI 仅 `setup` 命令，其他 CLI 命令在后续 Phase 实现

## Decisions

### D1: JWT 双 Token 机制

```
access_token（15min）  →  Authorization: Bearer <token>（内存/localStorage）
refresh_token（7d）    →  httpOnly Secure SameSite Cookie（浏览器自动携带）
```

- **access_token**：短期，存在前端内存（Pinia store），每次 API 请求通过 `Authorization: Bearer` 发送
- **refresh_token**：长期，httpOnly cookie，浏览器自动携带，不可被 JS 读取（防 XSS）
- **刷新流程**：API 返回 401 → 前端拦截器调用 `POST /auth/refresh`（自动带 cookie）→ 获取新 access_token → 重试原请求
- **登出流程**：access_token + refresh_token 均加入 Redis 黑名单（key: `bl:<token_hash>`，TTL 跟随各自过期时间），清除 cookie

**选择理由**：access_token 短过期限制泄露影响窗口，refresh_token httpOnly 防 XSS 窃取，Redis 黑名单解决 JWT 无状态登出难题。

**替代方案**：单 token 长过期——简单但泄露后无法撤销；session 模式——需要服务端状态，违背 JWT 无状态优势。

### D2: API Key 格式与安全

```
生成: uk_<8位随机prefix><64位随机secret>
存储: SHA-256(prefix + secret) → api_keys.key_hash
返回: 创建时一次性返回完整明文 uk_<prefix><secret>（之后不可获取）
```

- **prefix（8位）**：用于 API Key 列表展示（`uk_abc12345****...`），让用户识别是哪个 Key
- **secret（64位）**：`secrets.token_urlsafe(48)` 生成，约 288 位熵
- **key_hash**：`hashlib.sha256(f"{prefix}{secret}".encode()).hexdigest()`
- **认证时**：从 `Authorization: Bearer uk_xxx` 中提取 prefix 查数据库 → SHA-256 比对 → 返回用户

**选择理由**：prefix 方案参考 GitHub/Stripe API Key 设计，用户体验友好；SHA-256 哈希存储即使数据库泄露也无法还原明文 Key。

**替代方案**：UUID 格式——简单但不可识别；bcrypt 哈希——验证慢（API Key 高频请求不适用），SHA-256 对 API Key 场景足够。

### D3: 统一认证中间件

```python
async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> User:
    auth_header = request.headers.get("Authorization", "")
    
    # 1. 优先匹配 API Key
    if auth_header.startswith("Bearer uk_"):
        return await authenticate_api_key(auth_header, db)
    
    # 2. Fallback JWT
    if auth_header.startswith("Bearer "):
        return await authenticate_jwt(auth_header, db, request)
    
    raise HTTPException(status_code=401)
```

**选择理由**：同一依赖注入函数，所有路由无需关心认证方式。API Key 优先匹配（前缀 `uk_` 可区分），JWT 兜底。

### D4: Redis Token 黑名单策略

- Key 格式：`bl:access:<jti>` 或 `bl:refresh:<jti>`
- TTL：跟随各自过期时间（access 15min, refresh 7d）
- 每次认证时检查：JWT 的 `jti`（JWT ID）是否在黑名单中
- 登出 + 刷新时写入黑名单

**选择理由**：利用 Redis TTL 自动清理过期黑名单条目，无需定时任务。

### D5: 前端 Auth Store 设计

```typescript
// stores/auth.ts
interface AuthState {
  user: User | null
  accessToken: string | null  // 仅存内存，不持久化
  isAuthenticated: boolean
}
```

- `access_token` 存 Pinia store（内存），刷新页面后丢失，通过 cookie 的 refresh_token 自动恢复
- `user` 信息持久化到 localStorage（仅 id/username/email，不含敏感信息）
- 路由守卫 `beforeEach`：未认证 → `/auth/login`；已认证访问 `/auth/login` → 重定向 `/notes`
- API 客户端 401 拦截器：自动调用 `POST /auth/refresh` → 更新 store → 重试原请求（最多 1 次）

## Risks / Trade-offs

| 风险 | 概率 | 影响 | 缓解措施 |
|------|------|------|---------|
| refresh_token cookie 在移动端/CLI 不可用 | 中 | 低 | API Key 模式覆盖非浏览器场景 |
| Redis 不可用时所有认证失败 | 低 | 高 | 黑名单检查失败时降级为仅验证签名（允许合法 token 通过） |
| 前端 Token 刷新竞态（并发 401） | 中 | 中 | Pinia store 中加 `isRefreshing` 锁，并发请求排队等待刷新完成 |
| API Key 泄露后无法快速吊销 | 低 | 中 | `is_active=false` 即时生效，无需重启 |

## Open Questions

- **Q1**: 是否需要在注册时要求邮箱验证？→ **Phase 2 不需要**，MVP 先支持直接注册
- **Q2**: refresh_token 是否需要可轮换（refresh rotation）？→ **Phase 2 不做**，每次刷新签发新 token 但旧 token 仍有效直到过期
