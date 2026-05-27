# ureka 任务拆分

> 基于 design.md v0.1 | 2026-05-26

---

## Phase 1 — 项目基础搭建

| # | 任务 | 说明 |
|---|------|------|
| 1.1 | **Monorepo 项目初始化** | 创建 `backend/`、`frontend/` 目录结构，配置 `.gitignore`、`.env.example`、`README.md` |
| 1.2 | **Docker Compose 开发环境** | PostgreSQL 16 + pgvector + Redis + backend + frontend 的 compose 文件 |
| 1.3 | **后端骨架搭建** | FastAPI 应用入口 (`main.py`)、配置管理 (`pydantic-settings`)、数据库连接 (`asyncpg + SQLAlchemy`) |
| 1.4 | **数据库迁移工具** | Alembic 初始化，创建 `users` 表初始迁移 |
| 1.5 | **前端骨架搭建** | Vue 3 + Vite + TypeScript + Vue Router + Pinia，基础 AppLayout 布局 |

---

## Phase 2 — 认证与用户系统

| # | 任务 | 说明 |
|---|------|------|
| 2.1 | **用户注册/登录 API** | `/api/v1/auth/register`、`login`、`refresh`、`logout`，JWT access + refresh token |
| 2.2 | **API Key 管理** | 生成/吊销 API Key（`/api/v1/users/me/api-keys`） |
| 2.3 | **认证中间件** | 统一处理 JWT + API Key 两种认证方式，Redis token 黑名单 |
| 2.4 | **前端登录/注册页** | LoginView、RegisterView，auth store |
| 2.5 | **CLI 配置命令** | `ureka setup` 交互式配置 Server URL + API Key |

---

## Phase 3 — 笔记核心 CRUD

| # | 任务 | 说明 |
|---|------|------|
| 3.1 | **Note 数据模型** | SQLAlchemy model + Alembic 迁移（notes 表、全文搜索索引） |
| 3.2 | **笔记 CRUD API** | `GET/POST /notes`、`GET/PUT/DELETE /notes/{id}`，分页、过滤、排序 |
| 3.3 | **Markdown 文件存储** | 笔记内容以 `.md` 文件落盘，`file_storage.py` 服务 |
| 3.4 | **前端笔记列表页** | NoteListView（卡片列表、分页、过滤） |
| 3.5 | **前端编辑器** | NoteEditorView（Tiptap/Milkdown 集成，工具栏，Markdown 渲染） |
| 3.6 | **CLI 笔记命令** | `ureka new`、`ureka edit` |

---

## Phase 4 — 标签与分类

| # | 任务 | 说明 |
|---|------|------|
| 4.1 | **Tag 数据模型** | tags、note_tags 表 + 迁移 |
| 4.2 | **标签 CRUD API** | `/api/v1/tags` 完整 CRUD，按标签查笔记 |
| 4.3 | **Category 数据模型** | categories 表（支持层级）+ 迁移 |
| 4.4 | **分类 CRUD API** | `/api/v1/categories` 层级 CRUD |
| 4.5 | **前端标签/分类管理** | TagManager、CategoryManager 页面，笔记编辑器中的 TagSelector、CategorySelector |

---

## Phase 5 — 搜索

| # | 任务 | 说明 |
|---|------|------|
| 5.1 | **PostgreSQL 全文搜索** | tsvector 索引 + GIN，中文分词支持 |
| 5.2 | **搜索 API** | `GET /api/v1/search?q=&type=hybrid`，支持全文/语义/混合 |
| 5.3 | **前端搜索** | GlobalSearchBar（Ctrl+K 唤起）、搜索结果展示 |
| 5.4 | **CLI 搜索命令** | `ureka search <query>` |

---

## Phase 6 — 附件与每日笔记

| # | 任务 | 说明 |
|---|------|------|
| 6.1 | **附件数据模型** | attachments 表 + 迁移 |
| 6.2 | **附件上传/下载 API** | `/api/v1/attachments` 上传、下载、删除、关联笔记 |
| 6.3 | **每日笔记 API** | `/api/v1/daily` 按日期读写、DailyNote 模型 |
| 6.4 | **前端每日笔记页** | DailyNoteView + DateNavigator |
| 6.5 | **CLI 每日笔记命令** | `ureka daily` |

---

## Phase 7 — 前端完善与 CLI 收尾

| # | 任务 | 说明 |
|---|------|------|
| 7.1 | **前端路由完整** | 补充 Settings、ImportManager 等页面路由 |
| 7.2 | **UI 细节完善** | 暗色模式切换、响应式适配、Naive UI / Element Plus 集成 |
| 7.3 | **CLI TUI 主菜单** | `ureka` 交互式主菜单 |
| 7.4 | **CLI serve 命令** | `ureka serve` 启动 Web 服务 |

---

## Phase 8 — AI 与发现引擎（Phase 2+）

| # | 任务 | 说明 |
|---|------|------|
| 8.1 | **Embedding Pipeline** | 文本分块 + 向量生成 + pgvector 存储，异步任务 |
| 8.2 | **语义搜索** | 向量余弦相似度检索，混合搜索融合 |
| 8.3 | **发现引擎** | 今日重发现、灵感共振、随机邂逅、时间衰减算法 |
| 8.4 | **RAG 对话** | Chat API + WebSocket 流式响应 |
| 8.5 | **前端 DiscoveryWall** | 发现页、知识图谱 GraphView |
| 8.6 | **前端 Chat UI** | 对话界面、历史管理 |

---

## 执行顺序

MVP（Phase 1-6）：注册登录 → 笔记 CRUD → 标签 → 搜索 → 附件/每日笔记 → 基础 CLI + Web UI

AI 和发现引擎（Phase 8）在基础设施稳定后逐步接入。
