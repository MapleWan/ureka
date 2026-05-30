# Phase 1 技术设计

## Context

ureka 项目处于从零到一的阶段。当前仅有设计文档（`DESIGN.md`、`docs/requirements-spec.md`、`docs/development-plan.md`）和 HTML/CSS/JS 交互原型（`prototype/`）。Phase 1 需要搭建完整的开发环境骨架，为后续功能开发提供基础设施。

**约束条件**：
- 单人开发，需保持架构简洁
- 技术栈已确定：FastAPI + Vue 3 + PostgreSQL + Redis
- 设计系统已确定：Vercel Light + Linear Dark 双主题，CSS 变量在 `prototype/css/variables.css` 中已定义
- 目标交付物：Docker 化部署包

## Goals / Non-Goals

**Goals:**
- 提供 `docker compose up` 一键启动 PostgreSQL + Redis + Backend + Frontend 四个服务
- Backend 提供 FastAPI 骨架（含 Swagger UI、健康检查、结构化日志、统一响应格式）
- Frontend 提供 Vue 3 + TypeScript 骨架（含路由、三栏布局、设计 Token CSS 变量、基础组件库）
- Alembic 数据库迁移工具链就绪，users 表初始迁移可执行
- 前后端 Layer 0 打通：前端 API 客户端能请求到后端并正确处理响应

**Non-Goals:**
- 不实现任何业务功能（注册登录、笔记 CRUD 等属于 Phase 2+）
- 不实现 AI/发现引擎相关代码
- 不实现生产环境部署配置（Phase 9）
- 不实现完整的测试覆盖（Phase 9）
- 不迁移或重构 prototype 代码（prototype 保持独立，作为 UI 参考）

## Decisions

### D1: Monorepo 结构 — 扁平式 backend/ + frontend/

```
ureka/
├── backend/                    # Python FastAPI
│   ├── app/
│   │   ├── main.py             # FastAPI 应用入口
│   │   ├── config.py           # pydantic-settings 配置
│   │   ├── database.py         # SQLAlchemy async engine + session
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── deps.py         # 依赖注入（get_db 等）
│   │   │   └── v1/
│   │   │       └── router.py   # /api/v1/ 路由注册
│   │   ├── models/
│   │   │   └── base.py         # SQLAlchemy Base
│   │   ├── schemas/
│   │   │   └── common.py       # 统一响应模型
│   │   └── core/
│   │       ├── logging.py      # 结构化日志配置
│   │       └── exceptions.py   # 全局异常处理器
│   ├── alembic/                # 数据库迁移
│   ├── alembic.ini
│   ├── requirements.txt
│   ├── Dockerfile
│   └── pyproject.toml
├── frontend/                   # Vue 3 + TypeScript
│   ├── src/
│   │   ├── main.ts
│   │   ├── App.vue
│   │   ├── router/
│   │   ├── stores/
│   │   ├── views/
│   │   ├── components/
│   │   ├── styles/
│   │   │   └── tokens.css      # CSS 变量（来自 prototype）
│   │   ├── types/
│   │   └── utils/
│   │       └── api.ts          # API 客户端
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   ├── Dockerfile
│   └── index.html
├── docker-compose.yml
├── .env.example
├── .gitignore
├── DESIGN.md
├── README.md
├── docs/
└── prototype/                  # 保持独立，不纳入此 Phase
```

**选择理由**：扁平结构比 `packages/` monorepo 工具（如 Turborepo）更适合单人项目。前后端独立部署、独立技术栈，通过 HTTP API 通信，不需要共享 TypeScript/Python 包。`prototype/` 保持独立不迁移。

**替代方案**：使用 `packages/backend` + `packages/frontend` + Turborepo — 引入不必要的工具复杂度，对 1-2 人团队收益有限。

### D2: Docker Compose 四服务架构

```
┌──────────────────────────────────────────────────┐
│                  Docker Network                   │
│                                                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
│  │postgres  │  │  redis   │  │ backend  │  │ frontend │
│  │  :5432   │  │  :6379   │  │  :8000   │  │  :5173   │
│  │ pgvector │  │  alpine  │  │ FastAPI  │  │  Vite    │
│  │  pg16    │  │    7     │  │ hot-reload│ │  HMR     │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘
│       │             │             │             │
│       └─────────────┴──────┬──────┘             │
│                            │                    │
│                     ┌──────┴──────┐             │
│                     │   pgdata    │             │
│                     │   redisdata │             │
│                     │   (named   │             │
│                     │   volumes) │             │
│                     └─────────────┘             │
└──────────────────────────────────────────────────┘
```

- **PostgreSQL**: 使用 `pgvector/pgvector:pg16` 官方镜像，预装 pgvector 扩展。数据持久化到 `pgdata` 命名卷
- **Redis**: 使用 `redis:7-alpine` 轻量镜像，数据持久化到 `redisdata` 命名卷
- **Backend**: 自定义 Dockerfile，基于 `python:3.11-slim`，uvicorn 启动 `--reload`，volume 挂载 `./backend:/app` 实现热重载
- **Frontend**: 自定义 Dockerfile，基于 `node:20-alpine`，`vite` 开发服务器，volume 挂载 `./frontend/src:/app/src` 实现 HMR

**选择理由**：每个服务职责单一，volume 挂载实现热重载开发体验，pgvector 镜像免去手动安装扩展步骤。

**替代方案**：不使用 Docker，直接在宿主机运行 — 增加了环境不一致风险，且违背 "Docker 化部署" 的最终目标。

### D3: 后端架构 — 分层 + 依赖注入

```
Router → Deps (DI) → Service → Model (SQLAlchemy) → DB
  ↓                    ↓
Schemas              Utils
(Pydantic)           (logging, etc.)
```

- **Router 层**：薄层，仅做参数校验和响应格式化，调用 Service
- **Service 层**：业务逻辑，通过 Deps 注入 DB session
- **Model 层**：SQLAlchemy 2.0 Mapped 风格 ORM 模型
- **Schema 层**：Pydantic v2 模型，分离 Request/Response/DB 三种 Schema

**选择理由**：FastAPI 官方推荐的分层模式；依赖注入便于测试和模块解耦；薄 Router 层保证 Swagger 文档质量。

### D4: 前端架构 — Vue 3 Composition API + Pinia + UnoCSS + CSS 变量

- **路由**：Vue Router 4，所有页面占位组件，未登录跳转 `/auth/login`
- **状态管理**：Pinia 按模块拆分 Store
- **样式方案**：**UnoCSS 原子化 CSS 引擎 + CSS 变量 Token 体系**。UnoCSS 提供原子类（`text-primary`、`bg-surface`、`p-4` 等），底层色值全部引用 CSS 变量。CSS 变量（来自 `prototype/css/variables.css`）是设计 Token 的唯一真相来源，UnoCSS 是消费层。
- **UnoCSS 配置策略**：
  - `theme.colors` 映射到 CSS 变量：`primary: 'var(--text-primary)'`、`accent: 'var(--accent)'`、`surface: 'var(--bg-surface)'` 等
  - `theme.boxShadow` 映射 DESIGN.md 的 shadow-as-border 技法：`card: 'var(--shadow-md)'`、`ring: 'var(--shadow-ring)'` 等
  - 自定义 `shortcuts` 封装设计系统组合模式：`btn-primary` → `bg-accent text-white rounded-6px px-4 py-2` 等
  - 自定义 `rules` 支持设计系统特有的技法（如 luminance-stacking 暗色层级）
- **组件库**：自建基础组件（Button、Input、Card、Tag、Modal、Toast、Dropdown），遵循 `DESIGN.md` 规格。组件内部使用 UnoCSS 原子类实现样式，不写自定义 CSS（除复杂交互外）。不使用第三方 UI 库（Naive UI / Element Plus），因为设计系统已有精确的 Token 定义，第三方库样式覆盖成本高。
- **API 客户端**：基于 `fetch` 封装，拦截器处理 Token 附加和 401 自动刷新

**选择理由**：UnoCSS 比 Tailwind 更轻量（按需生成、无core runtime）、更灵活（自定义 rules/shortcuts 直接引用 CSS 变量）。CSS 变量仍是 Token 唯一来源，UnoCSS 只是提供了原子化的消费方式——不需要手写 `color: var(--text-primary)`，写成 `text-primary` 即可。这比纯原生 CSS 变量开发效率更高，同时保持了设计系统的精确控制力。自建基础组件 + UnoCSS 的组合既能保证设计一致性，又具备原子化 CSS 的开发效率。

**替代方案**：
- Naive UI / Element Plus — 快速启动但设计一致性差，样式覆盖成本高
- Tailwind CSS — 生态成熟但需要重写 Token 到 Tailwind 配置，且 runtime 更重
- 纯原生 CSS 变量（无原子引擎）— Token 控制力最强，但开发时需要手写大量 `var(--xxx)`，效率较低

### D5: 数据库迁移 — Alembic async 模式

- `alembic init -t async` 初始化，使用异步 driver
- `alembic/env.py` 读取 `DATABASE_URL`（来自环境变量或 `.env`），配置 SQLAlchemy async engine
- `alembic.ini` 中 `sqlalchemy.url` 留空，动态注入
- users 表初始迁移：`id` (UUID, PK)、`username` (unique)、`email` (unique)、`password_hash`、`is_active`、`created_at`、`updated_at`

**选择理由**：Alembic 是 SQLAlchemy 生态标准，async 模式与 FastAPI 的 async session 一致。

## Risks / Trade-offs

| 风险 | 概率 | 影响 | 缓解措施 |
|------|------|------|---------|
| pgvector 镜像兼容性问题 | 低 | 中 | 使用官方 `pgvector/pgvector:pg16` 镜像；已在 prototype 阶段验证 |
| Vite HMR 在 Docker 内失效 | 中 | 低 | Docker Compose 中配置 `watch` mode + `WATCHPACK_POLLING=true` 备选 |
| 自建 UI 组件后期维护成本高 | 中 | 中 | Phase 1 仅 7 个基础组件；后续可评估迁移到第三方库 |
| Alembic async 配置复杂 | 低 | 低 | 使用官方 `alembic init -t async` 模板，避免手写 env.py |
| Inter / JetBrains Mono 字体加载慢 | 低 | 低 | 使用 Google Fonts CDN 或自托管 woff2 文件 |

## Open Questions

- **Q1**: Frontend 是否使用 `<script setup>` 语法？ → **默认是**，这是 Vue 3 官方推荐
- **Q2**: 前端组件是用 SFC（单文件 .vue）还是 TSX？ → **默认 SFC**，与 Vue 生态工具链一致
- **Q3**: API 版本前缀使用 `/api/v1/` 还是直接 `/api/`？ → **使用 `/api/v1/`**，与需求规格一致，为未来 API 版本演进留空间
