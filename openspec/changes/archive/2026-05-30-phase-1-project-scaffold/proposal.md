# Phase 1 — 项目基础搭建

## Why

ureka 项目目前仅有设计文档和 HTML/CSS/JS 交互原型，缺少可运行的应用骨架。Phase 1 是开发计划的第一步，目标是搭建完整的 Monorepo 开发环境骨架，让 PostgreSQL + Redis + Backend + Frontend 四个服务能通过 `docker compose up` 一键启动，为后续 Phase 2-9 的功能开发奠定基础。

## What Changes

- **Monorepo 项目结构初始化**：创建 `backend/`、`frontend/` 目录结构，配置 `.gitignore`、`.env.example`、`README.md`
- **Docker Compose 开发环境**：配置 PostgreSQL 16（含 pgvector 扩展）、Redis 7、FastAPI 后端（热重载）、Vite 前端（HMR）四个容器服务
- **后端骨架搭建**：FastAPI 应用入口、pydantic-settings 配置管理、SQLAlchemy 2.0 async session 数据库连接、依赖注入模块、统一响应格式、健康检查端点、结构化日志、API 版本路由注册
- **数据库迁移初始化**：Alembic 配置 + users 表初始迁移
- **前端骨架搭建**：Vue 3 + TypeScript + Vite 项目、Vue Router 路由、Pinia 状态管理、UnoCSS 原子化 CSS 引擎（与 CSS 变量 Token 体系集成）、AppLayout 三栏布局、设计 Token CSS 变量（Light + Dark 双主题）、基础组件库（Button/Input/Card/Tag/Modal/Toast/Dropdown）、TypeScript 核心类型定义、API 客户端封装（含 Token 拦截器）

## Capabilities

### New Capabilities

- `project-scaffold`: Monorepo 目录结构、Docker Compose 四服务编排、开发环境配置
- `backend-foundation`: FastAPI 应用骨架，含配置管理、数据库连接、依赖注入、统一响应、健康检查、日志、API 路由注册
- `database-migration`: Alembic 数据库迁移工具链，含 users 表初始迁移
- `frontend-foundation`: Vue 3 + TypeScript 前端骨架，含路由、布局、设计 Token 系统、基础组件库、API 客户端

### Modified Capabilities

_无（全新项目，无已存在的能力需要修改）_

## Impact

- **目录结构**：新增 `backend/`、`frontend/` 目录，补充 `.gitignore`、`.env.example`、`README.md`
- **基础设施**：新增 `docker-compose.yml`（含 PostgreSQL 16 + pgvector、Redis 7、Backend、Frontend 四个服务）
- **后端技术栈**：FastAPI + SQLAlchemy 2.0 async + asyncpg + Alembic + Pydantic
- **前端技术栈**：Vue 3 + TypeScript + Vite + Vue Router + Pinia + UnoCSS
- **设计系统**：基于 `DESIGN.md` 的 CSS 变量双主题 Token 体系落地到前端
- **现有原型**：`prototype/` 目录保持不变，前端骨架参考其布局和设计语言
