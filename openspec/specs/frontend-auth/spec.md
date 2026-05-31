# Frontend Auth Specification

## ADDED Requirements

### Requirement: 登录页面
系统 SHALL 在 `/auth/login` 路由渲染登录表单，包含 email 输入框、password 输入框、Login 按钮和 "Don't have an account? Register" 链接。登录成功后将 access_token 存入 Pinia Auth Store 并跳转到 `/notes`，失败显示错误信息。

#### Scenario: 成功登录跳转
- **WHEN** 用户输入正确的 email 和 password 并提交
- **THEN** 调用 POST /api/v1/auth/login
- **AND** access_token 存入 Pinia store
- **AND** 路由跳转到 /notes
- **AND** 若 URL 含 ?redirect=/xxx，登录后跳转到 /xxx

#### Scenario: 登录失败提示
- **WHEN** 用户输入错误的密码并提交
- **THEN** 页面显示 "Invalid email or password" 错误提示
- **AND** 不清空已填写表单

### Requirement: 注册页面
系统 SHALL 在 `/auth/register` 路由渲染注册表单，包含 username、email、password、confirm password 输入框，前端校验密码一致性，注册成功后自动登录并跳转 /notes。

#### Scenario: 成功注册并自动登录
- **WHEN** 用户填写合法 username、email、password 并提交
- **THEN** 调用 POST /api/v1/auth/register 创建用户
- **AND** 自动调用 POST /api/v1/auth/login 获取 token
- **AND** 跳转到 /notes

#### Scenario: 前端密码校验
- **WHEN** password 和 confirm password 不一致
- **THEN** 前端阻止提交，显示 "Passwords do not match" 错误

### Requirement: Pinia Auth Store
系统 SHALL 实现 `stores/auth.ts`，管理 `user`、`accessToken`、`isAuthenticated` 状态，提供 `login()`、`register()`、`logout()`、`refreshToken()`、`fetchUser()` actions。accessToken 仅存内存不持久化，user 基本信息持久化到 localStorage。

#### Scenario: 刷新页面后恢复登录态
- **WHEN** 用户刷新浏览器（accessToken 丢失）
- **THEN** Auth Store 初始化时调用 POST /auth/refresh（自动带 cookie）获取新 access_token
- **AND** 若 refresh 成功，从 localStorage 恢复 user 信息
- **AND** 若 refresh 失败（401），清除 user 信息，标记未认证

#### Scenario: 登出清除状态
- **WHEN** 用户点击登出
- **THEN** 调用 DELETE /api/v1/auth/logout
- **AND** 清除 accessToken（内存）、user（localStorage）
- **AND** 路由跳转到 /auth/login

### Requirement: 路由守卫
系统 SHALL 在 Vue Router `beforeEach` 守卫中检查认证状态：未认证访问受保护路由 → 重定向 `/auth/login?redirect=<原路径>`；已认证访问 `/auth/login` 或 `/auth/register` → 重定向 `/notes`。

#### Scenario: 未登录拦截
- **WHEN** 用户未登录，直接访问 `/notes`
- **THEN** 自动跳转到 `/auth/login?redirect=%2Fnotes`

#### Scenario: 已登录跳过登录页
- **WHEN** 用户已登录，访问 `/auth/login`
- **THEN** 自动跳转到 `/notes`

### Requirement: Token 自动刷新
系统 SHALL 在 API 客户端 401 拦截器中实现自动刷新：检测到 401 → 调用 POST /auth/refresh → 成功则更新 accessToken 并重试原请求（仅 1 次）；失败则跳转登录页。并发 401 请求使用 `isRefreshing` 锁排队。

#### Scenario: 单次 401 自动恢复
- **WHEN** API 请求返回 401 且 refresh_token 有效
- **THEN** 自动刷新 access_token
- **AND** 重试原请求，用户无感知

#### Scenario: 并发 401 排队
- **WHEN** 3 个 API 请求同时返回 401
- **THEN** 仅第 1 个请求触发刷新
- **AND** 其余 2 个等待刷新完成后重试

#### Scenario: 刷新失败跳转登录
- **WHEN** API 请求返回 401 且 refresh 也失败
- **THEN** 清除 auth 状态，跳转 /auth/login
