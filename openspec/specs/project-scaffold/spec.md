# Project Scaffold Specification

## ADDED Requirements

### Requirement: Docker Compose 四服务编排
系统 SHALL 提供 `docker-compose.yml`，定义 PostgreSQL 16（含 pgvector）、Redis 7、Backend（FastAPI）、Frontend（Vite）四个服务，支持 `docker compose up` 一键启动所有服务并建立服务间网络通信。

#### Scenario: 开发环境一键启动
- **WHEN** 开发者执行 `docker compose up -d`
- **THEN** 四个服务全部启动成功
- **AND** PostgreSQL 在 5432 端口可连接，pgvector 扩展已启用
- **AND** Redis 在 6379 端口可连接
- **AND** Backend 在 8000 端口可访问
- **AND** Frontend 在 5173 端口可访问

#### Scenario: 服务间网络互通
- **WHEN** Backend 服务启动后
- **THEN** Backend 可通过 hostname `db` 连接 PostgreSQL
- **AND** Backend 可通过 hostname `redis` 连接 Redis

#### Scenario: Backend 代码热重载
- **WHEN** 开发者修改 `backend/app/` 下的 Python 文件
- **THEN** uvicorn 自动重载 Backend 服务，无需手动重启

#### Scenario: Frontend 代码热更新
- **WHEN** 开发者修改 `frontend/src/` 下的源文件
- **THEN** Vite HMR 自动推送更新到浏览器，无需手动刷新

### Requirement: 数据持久化
系统 SHALL 为 PostgreSQL 和 Redis 配置 Docker 命名卷，确保容器重启或重建后数据不丢失。

#### Scenario: PostgreSQL 数据持久化
- **WHEN** PostgreSQL 容器被停止并重新创建
- **THEN** 之前的数据库、表和数据完整保留

#### Scenario: Redis 数据持久化
- **WHEN** Redis 容器被停止并重新创建
- **THEN** 之前的缓存数据完整保留

### Requirement: Monorepo 项目目录结构
系统 SHALL 提供清晰的 Monorepo 目录结构，包含 `backend/`、`frontend/`、`docs/`、`prototype/` 目录，以及 `.gitignore`、`.env.example`、`README.md` 配置文件。

#### Scenario: 目录结构完整性
- **WHEN** 新开发者克隆仓库后
- **THEN** 目录结构包含 `backend/`、`frontend/`、`docs/`、`prototype/` 目录
- **AND** `.env.example` 包含所有必要配置项模板及注释
- **AND** `.gitignore` 排除了 `__pycache__/`、`.venv/`、`.env`、`node_modules/`、`data/`、`dist/` 等敏感和构建产物

#### Scenario: README 快速开始指南
- **WHEN** 开发者阅读 README.md
- **THEN** 可以按文档步骤完成环境启动
- **AND** 了解项目技术栈、目录结构和基本开发流程

### Requirement: 环境变量配置模板
系统 SHALL 提供 `.env.example` 模板文件，包含 `DATABASE_URL`、`REDIS_URL`、`SECRET_KEY` 等所有必需环境变量及其注释说明。

#### Scenario: 环境变量模板可用
- **WHEN** 开发者复制 `.env.example` 为 `.env`
- **THEN** 所有必填配置项有清晰的注释说明
- **AND** 默认值适合本地开发环境
