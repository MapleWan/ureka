# Backend Foundation Specification

## ADDED Requirements

### Requirement: FastAPI 应用入口
系统 SHALL 提供 FastAPI 应用入口文件 `backend/app/main.py`，包含 CORS 中间件配置、应用生命周期管理、根路径端点 `GET /` 返回服务状态信息。

#### Scenario: 根路径返回服务状态
- **WHEN** 客户端请求 `GET /`
- **THEN** 系统返回 JSON `{"status": "ok"}` 及 200 状态码

#### Scenario: CORS 中间件生效
- **WHEN** 前端应用（不同端口）发起跨域 API 请求
- **THEN** 后端正确响应，不出现 CORS 错误
- **AND** CORS 允许的来源通过环境变量 `CORS_ORIGINS` 配置

### Requirement: 配置管理
系统 SHALL 使用 pydantic-settings 实现类型安全的配置管理，从 `.env` 文件和环境变量中读取所有配置项，包含 `DATABASE_URL`、`REDIS_URL`、`SECRET_KEY`、`CORS_ORIGINS` 等字段。

#### Scenario: 配置正确加载
- **WHEN** 应用启动时 `.env` 文件存在
- **THEN** `Settings` 对象包含所有配置字段，值类型正确
- **AND** 未配置的必填字段在启动时报错，给出明确提示

#### Scenario: 环境变量优先级高于 .env
- **WHEN** 同一配置项在 `.env` 和环境变量中都存在
- **THEN** 最终使用环境变量的值

### Requirement: 数据库连接模块
系统 SHALL 基于 SQLAlchemy 2.0 和 asyncpg 实现异步数据库连接管理，包含 async engine 创建、async session factory 和连接池配置。

#### Scenario: 异步数据库连接
- **WHEN** 应用启动且 PostgreSQL 可连接
- **THEN** async engine 成功创建，连接池可用
- **AND** async session 可正常执行查询

#### Scenario: 数据库连接失败处理
- **WHEN** PostgreSQL 不可达
- **THEN** 应用启动时或首次请求时抛出明确错误信息
- **AND** 错误日志包含连接详情

### Requirement: 依赖注入模块
系统 SHALL 提供 FastAPI 依赖注入函数，至少包含 `get_db()` 用于提供异步数据库 session，并预留 `get_current_user()` 供后续 Phase 实现。

#### Scenario: 路由注入数据库会话
- **WHEN** API 路由函数声明 `db = Depends(get_db)`
- **THEN** 每次请求自动注入一个新的 async session
- **AND** 请求结束后 session 自动关闭

### Requirement: 统一响应格式
系统 SHALL 定义统一的 JSON 响应格式 `{"code": 0, "message": "ok", "data": {...}}`，错误响应格式 `{"code": 40001, "message": "error description", "data": null}`，并通过全局异常处理器确保所有异常都返回该格式。

#### Scenario: 成功响应统一格式
- **WHEN** API 请求处理成功
- **THEN** 响应 JSON 包含 `code`、`message`、`data` 三个字段
- **AND** `code` 为 0

#### Scenario: 未处理异常返回统一错误格式
- **WHEN** API 请求处理过程中发生未预期的异常
- **THEN** 响应 JSON 仍包含 `code`、`message`、`data` 三个字段
- **AND** HTTP 状态码为 500
- **AND** 错误详情被记录到日志

#### Scenario: 请求参数校验失败返回统一格式
- **WHEN** API 请求参数不满足 Pydantic 校验规则
- **THEN** 响应 JSON 使用统一错误格式
- **AND** `message` 包含具体的校验失败信息
- **AND** HTTP 状态码为 422

### Requirement: 健康检查端点
系统 SHALL 提供 `GET /health` 端点，返回 PostgreSQL 和 Redis 的连接状态。

#### Scenario: 所有组件健康
- **WHEN** 客户端请求 `GET /health`
- **AND** PostgreSQL 和 Redis 均可连接
- **THEN** 返回 `{"database": "ok", "redis": "ok", "status": "healthy"}` 及 200 状态码

#### Scenario: 数据库不可用
- **WHEN** 客户端请求 `GET /health`
- **AND** PostgreSQL 不可连接
- **THEN** 返回 `{"database": "unavailable", "redis": "ok", "status": "unhealthy"}` 及 503 状态码

### Requirement: 结构化日志
系统 SHALL 配置结构化日志系统，支持分级输出（DEBUG/INFO/WARN/ERROR），日志格式为 JSON，同时输出到控制台和文件。

#### Scenario: 控制台日志输出
- **WHEN** 应用运行中
- **THEN** 所有级别的日志输出到控制台
- **AND** 日志格式为结构化 JSON

#### Scenario: 文件日志输出
- **WHEN** 应用运行中且日志级别为 INFO
- **THEN** INFO 及以上级别的日志写入 `logs/app.log`
- **AND** 日志包含时间戳、级别、模块名、消息

### Requirement: API 版本路由注册
系统 SHALL 通过 FastAPI Router 实现 `/api/v1/` 前缀的版本化路由，支持模块化路由注册，并在 Swagger UI 中按模块分组展示。

#### Scenario: Swagger UI 可访问
- **WHEN** 开发者访问 `http://localhost:8000/docs`
- **THEN** Swagger UI 正常展示
- **AND** 根路径和健康检查端点可见

#### Scenario: API 版本前缀生效
- **WHEN** 开发者注册一个 `/notes` 路由到 v1 router
- **THEN** 实际访问路径为 `/api/v1/notes`
- **AND** Swagger UI 中按模块 tag 分组展示
