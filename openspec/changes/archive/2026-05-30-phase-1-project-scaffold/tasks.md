# Phase 1 任务清单

## 1. Monorepo 项目结构初始化

- [x] 1.1 创建项目目录结构：`backend/`、`frontend/`、`docs/`，确保与现有 `prototype/`、`DESIGN.md` 共存
- [x] 1.2 编写 `.gitignore`：排除 `__pycache__/`、`.venv/`、`.env`、`node_modules/`、`data/`、`dist/`、`logs/`、`.DS_Store`
- [x] 1.3 编写 `.env.example`：包含 `DATABASE_URL`、`REDIS_URL`、`SECRET_KEY`、`CORS_ORIGINS`、`AI_PROVIDER`、`EMBEDDING_MODEL`、`CHAT_MODEL` 等完整模板及注释
- [x] 1.4 编写 `README.md`：项目简介、快速开始、目录结构说明、技术栈介绍

## 2. Docker Compose 开发环境

- [x] 2.1 编写 PostgreSQL 服务配置（`pgvector/pgvector:pg16` 镜像，5432 端口，`pgdata` 命名卷，环境变量注入）
- [x] 2.2 编写 Redis 服务配置（`redis:7-alpine` 镜像，6379 端口，`redisdata` 命名卷）
- [x] 2.3 编写 Backend 服务 Dockerfile（`python:3.11-slim` 基础镜像，安装依赖，uvicorn `--reload` 启动）和 Compose 服务定义（volume 挂载 `./backend:/app`，端口 8000）
- [x] 2.4 编写 Frontend 服务 Dockerfile（`node:20-alpine` 基础镜像，`npm install`，`vite` 开发服务器启动）和 Compose 服务定义（volume 挂载 `./frontend/src:/app/src`，端口 5173）
- [x] 2.5 配置 Docker 网络和服务间通信，验证 `backend` 可通过 hostname `db`、`redis` 连接

## 3. 后端骨架搭建

- [x] 3.1 创建 `backend/app/main.py`：FastAPI 应用入口，CORS 中间件（`allow_origins` 从 `CORS_ORIGINS` 环境变量读取），`GET /` 返回 `{"status": "ok"}`
- [x] 3.2 创建 `backend/app/config.py`：pydantic-settings `Settings` 类，包含 `DATABASE_URL`、`REDIS_URL`、`SECRET_KEY`、`CORS_ORIGINS` 等字段，从 `.env` 加载
- [x] 3.3 创建 `backend/app/database.py`：SQLAlchemy 2.0 async engine + async session factory（`asyncpg` driver），连接池配置
- [x] 3.4 创建 `backend/app/api/deps.py`：`get_db()` 依赖注入函数（async generator，yield session），预留 `get_current_user()` 函数签名
- [x] 3.5 创建 `backend/app/schemas/common.py`：统一响应模型 `ApiResponse[T]`（`code`, `message`, `data`）、`ErrorResponse`
- [x] 3.6 创建 `backend/app/core/exceptions.py`：全局异常处理器（`AppException` 自定义异常 + 通用 `Exception` handler），返回统一错误格式
- [x] 3.7 创建 `backend/app/core/logging.py`：结构化日志配置（JSON 格式，`DEBUG/INFO/WARN/ERROR` 分级，控制台 + 文件输出）
- [x] 3.8 创建 `backend/app/api/v1/router.py`：`/api/v1/` 前缀路由注册，支持后续模块化挂载
- [x] 3.9 创建 `GET /health` 端点：检查 PostgreSQL（`SELECT 1`）和 Redis（`PING`）连接状态，返回 `{"database": "...", "redis": "...", "status": "..."}`
- [x] 3.10 创建 `backend/requirements.txt` 和 `backend/pyproject.toml`：声明 `fastapi`、`uvicorn`、`sqlalchemy[asyncio]`、`asyncpg`、`pydantic-settings`、`pydantic`、`alembic`、`redis`、`python-jose`、`passlib[bcrypt]` 等依赖
- [x] 3.11 创建 `backend/Dockerfile`：多阶段构建（开发阶段：安装依赖 + uvicorn reload；生产阶段留 TODO）

## 4. 数据库迁移初始化

- [x] 4.1 初始化 Alembic：`alembic init -t async`，输出到 `backend/alembic/`
- [x] 4.2 配置 `alembic/env.py`：从 `backend/app/config.py` 读取 `DATABASE_URL`，设置 `target_metadata`（导入 SQLAlchemy Base），配置 async engine
- [x] 4.3 更新 `alembic.ini`：`sqlalchemy.url` 留空（由 `env.py` 动态注入）
- [x] 4.4 创建 `backend/app/models/base.py`：SQLAlchemy 2.0 `DeclarativeBase`
- [x] 4.5 创建 `backend/app/models/user.py`：`User` 模型（`id` UUID PK, `username` unique, `email` unique, `password_hash`, `is_active`, `created_at`, `updated_at`）
- [x] 4.6 生成 users 表初始迁移：`alembic revision --autogenerate -m "create_users_table"`，验证 `alembic upgrade head` 和 `alembic downgrade -1` 均正常工作
- [x] 4.7 连接 Alembic 与 Docker：在 Backend Dockerfile 或 Compose 中确保 `alembic upgrade head` 可在容器启动时执行

## 5. 前端骨架搭建

- [x] 5.1 使用 Vite 创建 Vue 3 + TypeScript 项目：`npm create vite@latest frontend -- --template vue-ts`
- [x] 5.2 安装核心依赖：`vue-router@4`、`pinia`、`unocss`（含 `@unocss/preset-uno`、`@unocss/vite`），配置 `vite.config.ts`（含 API 代理到 Backend + UnoCSS 插件注册）
- [x] 5.3 创建 `frontend/src/styles/tokens.css`：从 `prototype/css/variables.css` 迁移完整的 CSS 变量体系（共享 Token + Light/Dark 主题 + Reset + 滚动条样式）
- [x] 5.4 创建 `frontend/uno.config.ts`：UnoCSS 配置（`theme.colors` 映射到 CSS 变量如 `accent: 'var(--accent)'`、`presets: [presetUno()]`、`shortcuts` 封装 `btn-primary`/`card-surface` 等设计系统组合模式、`rules` 支持 shadow-as-border 等特有技法）
- [x] 5.5 创建 `frontend/src/types/index.ts`：定义 `Note`、`Tag`、`Category`、`User`、`UserPreferences`、`ApiKey`、`ApiResponse<T>` 等核心 TypeScript 类型
- [x] 5.6 创建 `frontend/src/utils/api.ts`：基于 `fetch` 的 HTTP 客户端封装，含 `Authorization` header 附加、统一 JSON 解析、基础错误处理
- [x] 5.7 创建 `frontend/src/router/index.ts`：配置所有路由（`/notes`、`/notes/:id`、`/discovery`、`/graph`、`/chat`、`/chat/:sessionId`、`/daily`、`/daily/:date`、`/tags`、`/categories`、`/imports`、`/settings`、`/auth/login`、`/auth/register`），每个路由对应占位视图组件
- [x] 5.8 创建 `AppLayout.vue`：Header（高 56px，标题 + 搜索 + 新建按钮 + 用户头像占位）+ Sidebar（宽 260px，品牌标识 + 导航菜单 + 搜索框 + 快捷操作）+ Content（`<router-view />`）三栏布局
- [x] 5.9 创建 `SidebarNav.vue`：导航菜单组件（Library、Discovery、Graph、Chat、Daily 分区，含 active 状态和图标占位），参考 `prototype/css/layout.css` 的样式
- [x] 5.10 创建 `AppHeader.vue`：页面标题 + 全局搜索条 + 新建按钮 + 用户头像占位 + 主题切换按钮，参考 prototype 交互
- [x] 5.11 创建基础 UI 组件：
  - [x] 5.11.1 `BaseButton.vue`：Primary/Secondary/Ghost 三种变体，通过 props 切换，符合 DESIGN.md 规格
  - [x] 5.11.2 `BaseInput.vue`：含 label、placeholder、error message、disabled 状态，focus ring 效果
  - [x] 5.11.3 `BaseCard.vue`：双主题适配（Light shadow-as-border + Dark luminance-stacking）
  - [x] 5.11.4 `BaseTag.vue`：normal/ai 变体（颜色差异），9999px 全圆角
  - [x] 5.11.5 `BaseModal.vue`：半透明遮罩 + Teleport 渲染 + 12px 圆角 + Esc 关闭
  - [x] 5.11.6 `BaseToast.vue`：右上角弹出 + 3 秒自动消失 + info/success/warning/error 类型 + 动画
  - [x] 5.11.7 `BaseDropdown.vue`：click 触发 + 分隔线 + hover 高亮选项
- [x] 5.12 创建占位视图组件（每个含最小骨架，保证路由可切换）：
  - [x] 5.12.1 `NoteListView.vue`
  - [x] 5.12.2 `NoteEditorView.vue`
  - [x] 5.12.3 `DiscoveryWallView.vue`
  - [x] 5.12.4 `GraphView.vue`
  - [x] 5.12.5 `ChatView.vue`
  - [x] 5.12.6 `DailyNoteView.vue`
  - [x] 5.12.7 `TagManagerView.vue`
  - [x] 5.12.8 `CategoryManagerView.vue`
  - [x] 5.12.9 `ImportManagerView.vue`
  - [x] 5.12.10 `SettingsView.vue`
  - [x] 5.12.11 `LoginView.vue`
  - [x] 5.12.12 `RegisterView.vue`
- [x] 5.13 更新 `App.vue`：挂载 `AppLayout`，引入 `tokens.css`，设置 `data-theme` 属性
- [x] 5.14 创建 `frontend/Dockerfile`：基于 `node:20-alpine`，`npm ci` + `npm run dev -- --host 0.0.0.0`

## 6. 端到端验证

- [x] 6.1 `docker compose up` 启动四个服务，确认全部无报错运行
- [x] 6.2 浏览器访问 `http://localhost:5173`，确认三栏布局正常渲染
- [x] 6.3 浏览器访问 `http://localhost:8000/docs`，确认 Swagger UI 可访问，`GET /` 和 `GET /health` 端点可见
- [x] 6.4 执行 `curl http://localhost:8000/health`，确认返回数据库和 Redis 连接状态
- [x] 6.5 执行 `docker compose exec backend alembic upgrade head`，确认 users 表创建成功
- [x] 6.6 通过 Sidebar 导航点击各路由，确认所有页面占位组件正常切换
- [x] 6.7 修改前端源码，确认 Vite HMR 自动刷新浏览器
- [x] 6.8 修改后端源码，确认 uvicorn reload 自动重载
- [x] 6.9 手动切换 `data-theme` 属性，确认 Light/Dark 双主题 CSS 变量全部生效
