# ureka — 开发计划书

> 版本：v1.0 | 日期：2026-05-30 | 基于 requirements-spec.md v1.0

---

## 目录

1. [项目概述](#一项目概述)
2. [开发策略与里程碑](#二开发策略与里程碑)
3. [Phase 1 — 项目基础搭建（第 1-2 周）](#三phase-1--项目基础搭建)
4. [Phase 2 — 认证与用户系统（第 2-4 周）](#四phase-2--认证与用户系统)
5. [Phase 3 — 笔记核心 CRUD（第 4-6 周）](#五phase-3--笔记核心-crud)
6. [Phase 4 — 标签与分类（第 6-7 周）](#六phase-4--标签与分类)
7. [Phase 5 — 搜索系统（第 7-8 周）](#七phase-5--搜索系统)
8. [Phase 6 — 附件与每日笔记（第 8-10 周）](#八phase-6--附件与每日笔记)
9. [Phase 7 — 前端完善与 CLI（第 10-12 周）](#九phase-7--前端完善与-cli)
10. [Phase 8 — AI 与发现引擎（第 12-18 周）](#十phase-8--ai-与发现引擎)
11. [Phase 9 — 测试、优化与上线（第 18-20 周）](#十一phase-9--测试优化与上线)
12. [团队与资源规划](#十二团队与资源规划)
13. [风险管理](#十三风险管理)
14. [技术债务管理](#十四技术债务管理)
15. [质量保证策略](#十五质量保证策略)
16. [部署与运维计划](#十六部署与运维计划)

---

## 一、项目概述

### 1.1 项目信息

| 项目 | 详情 |
|------|------|
| 项目名称 | ureka — 发现式个人知识库 |
| 项目类型 | Web 应用 + CLI 工具 |
| 技术栈 | FastAPI + Vue 3 + PostgreSQL + Redis |
| 开发模式 | 单人开发 / 小团队（1-2 人） |
| 预计总工期 | 16-20 周（约 4-5 个月） |
| 目标交付物 | Docker 化部署包 + 源代码 + 文档 |

### 1.2 开发策略

采用**分阶段增量交付**策略：

1. **MVP（Phase 1-6，8-10 周）**：交付可用的基础知识库（注册登录、笔记 CRUD、标签、搜索、附件、每日笔记）
2. **完善（Phase 7，2 周）**：UI 细节打磨、CLI 收尾、响应式适配
3. **AI 增强（Phase 8，4-6 周）**：发现引擎、语义搜索、RAG 对话、知识图谱
4. **稳定化（Phase 9，2 周）**：测试、性能优化、文档、上线

### 1.3 开发环境

| 工具 | 版本/说明 |
|------|----------|
| 代码管理 | Git + GitHub |
| 项目管理 | GitHub Projects / Linear |
| 容器环境 | Docker Desktop / OrbStack |
| 后端 IDE | VS Code + Python/Pylance 插件 |
| 前端 IDE | VS Code + Volar/Vue 插件 |
| API 测试 | REST Client 插件 / Swagger UI |
| 数据库管理 | DBeaver / TablePlus |

---

## 二、开发策略与里程碑

### 2.1 里程碑概览

```
Week  1-2  ████████████  M1: 项目骨架跑通
Week  2-4  ████████████  M2: 用户可注册登录
Week  4-6  ████████████  M3: 笔记增删改查可用
Week  6-7  ████████████  M4: 标签分类系统完成
Week  7-8  ████████████  M5: 全文搜索上线
Week  8-10 ████████████  M6: MVP 功能完整
Week 10-12 ████████████  M7: UI/CLI 完善版
Week 12-18 ████████████  M8: AI 增强版
Week 18-20 ████████████  M9: v1.0 正式发布
```

### 2.2 里程碑定义

| 里程碑 | 时间点 | 交付物 | 验收方式 |
|--------|--------|--------|---------|
| M1 | Week 2 末 | 项目骨架 + Docker 环境 + 空壳前后端 | `docker compose up` 启动 4 个服务无报错 |
| M2 | Week 4 末 | 注册/登录/Token 刷新/登出 API + 前端页面 | 手动注册 → 登录 → Token 刷新 → 登出流程走通 |
| M3 | Week 6 末 | 笔记列表 + 编辑器 + Markdown 渲染 | 创建 10 条笔记，列表正确展示，编辑器可用 |
| M4 | Week 7 末 | 标签 CRUD + 分类树 + 关联笔记 | 创建标签 → 关联笔记 → 按标签过滤 → 分类浏览 |
| M5 | Week 8 末 | 全文搜索 + 搜索 UI | 搜索关键词 → 毫秒级返回 → 高亮展示 |
| M6 | Week 10 末 | 附件上传下载 + 每日笔记 + CLI 基础命令 | MVP 全部验收标准通过 |
| M7 | Week 12 末 | 暗色模式 + 响应式 + CLI TUI + 设置页 | UI 一致性审查通过 |
| M8 | Week 18 末 | 发现引擎 + 语义搜索 + RAG 对话 + 图谱 | AI 功能演示通过 |
| M9 | Week 20 末 | 测试覆盖达标 + 性能达标 + 文档完整 | v1.0 发布清单全部打勾 |

---

## 三、Phase 1 — 项目基础搭建

> **时间**：Week 1-2（约 10 个工作日）
> **目标**：搭建完整的开发环境骨架，前后端能跑通

### 任务清单

#### 1.1 Monorepo 项目结构初始化

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 1.1.1 创建项目目录结构 | 0.5d | backend/、frontend/、docs/、data/ 目录 | 目录结构符合 design.md 规划 |
| 1.1.2 配置 .gitignore | 0.25d | 忽略 __pycache__/、.venv/、.env、node_modules/、data/、dist/ | 敏感文件不会被 git track |
| 1.1.3 编写 .env.example | 0.25d | DATABASE_URL、REDIS_URL、SECRET_KEY、AI 配置等完整模板 | 所有配置项有清晰注释 |
| 1.1.4 编写 README.md | 0.5d | 项目简介、快速开始、目录结构、技术栈说明 | 新开发者能按文档启动项目 |

#### 1.2 Docker Compose 开发环境

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 1.2.1 编写 PostgreSQL 服务配置 | 0.5d | pgvector/pgvector:pg16 容器，端口 5432 | `docker compose up db` 启动成功，pgvector 扩展可用 |
| 1.2.2 编写 Redis 服务配置 | 0.25d | redis:7-alpine 容器，端口 6379 | Redis 可连接 |
| 1.2.3 编写 Backend 服务配置 | 0.5d | FastAPI 开发容器，volume 挂载热重载 | Backend 修改代码自动重启 |
| 1.2.4 编写 Frontend 服务配置 | 0.5d | Vite 开发服务器容器，HMR 可用 | 前端修改浏览器自动刷新 |
| 1.2.5 配置网络与数据卷 | 0.25d | 服务间网络通信 + pgdata 持久卷 | 各服务间可互相访问 |

#### 1.3 后端骨架搭建

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 1.3.1 创建 FastAPI 应用入口 | 0.5d | backend/app/main.py，CORS 中间件 | GET / → {"status": "ok"} |
| 1.3.2 配置管理（pydantic-settings）| 0.5d | backend/app/config.py，读取 .env | 数据库 URL 等配置正确加载 |
| 1.3.3 数据库连接模块 | 1d | backend/app/database.py，asyncpg + SQLAlchemy 2.0 async session | 异步连接池正常工作 |
| 1.3.4 依赖注入模块 | 0.5d | backend/app/api/deps.py，get_db, get_current_user 骨架 | 路由层可注入 DB session |
| 1.3.5 统一响应/错误处理 | 0.5d | 统一 JSON 响应格式 + 全局异常处理器 | 所有接口返回统一格式 |
| 1.3.6 健康检查端点 | 0.25d | GET /health → DB + Redis 连接状态 | 健康检查返回各组件状态 |
| 1.3.7 日志配置 | 0.25d | 结构化日志，分级输出 | 控制台 + 文件日志正常 |
| 1.3.8 API 版本路由注册 | 0.25d | /api/v1/ 路由前缀 + 模块化路由注册 | Swagger UI 可见各模块 |

#### 1.4 数据库迁移工具初始化

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 1.4.1 Alembic 初始化 | 0.25d | backend/alembic/ 目录初始化 | `alembic init` 完成 |
| 1.4.2 配置数据库连接 | 0.25d | alembic/env.py 读取 DATABASE_URL | `alembic current` 正确连接 |
| 1.4.3 创建 users 初始迁移 | 0.5d | 首个迁移文件 → users 表 | `alembic upgrade head` 建表成功 |

#### 1.5 前端骨架搭建

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 1.5.1 Vite + Vue 3 + TypeScript 项目创建 | 0.5d | frontend/ 项目目录 | `npm run dev` 启动 Vite |
| 1.5.2 安装依赖 | 0.25d | Vue Router, Pinia, Naive UI/Element Plus, D3.js | package.json 依赖完整 |
| 1.5.3 路由配置 | 0.5d | frontend/src/router/index.ts，所有路由占位 | 路由跳转正确渲染对应组件 |
| 1.5.4 AppLayout 布局组件 | 1d | Header + Sidebar + Content 三栏布局 | 布局还原 prototype 效果 |
| 1.5.5 Sidebar 导航组件 | 0.5d | 导航菜单 + 搜索框 + 快捷操作 | 点击导航切换页面 |
| 1.5.6 Header 组件 | 0.5d | 标题 + 全局搜索 + 新建按钮 + 用户头像区 | Header 元素齐全 |
| 1.5.7 设计 Token 变量 | 1d | CSS variables（Light + Dark 双主题） | 复制 prototype/css/variables.css 的 token 体系 |
| 1.5.8 基础组件库搭建 | 1d | Button、Input、Card、Tag、Modal、Toast、Dropdown | 组件样式符合 DESIGN.md 规格 |
| 1.5.9 TypeScript 类型定义 | 0.5d | Note, Tag, Category, User, ApiKey 等核心类型 | 类型定义覆盖核心实体 |
| 1.5.10 API 客户端封装 | 0.5d | 基于 fetch/axios 的 API 客户端 + 拦截器 | Token 自动附加 + 401 自动刷新 |

### Phase 1 交付验收

- [ ] `docker compose up` 启动 PostgreSQL + Redis + Backend + Frontend 四个服务
- [ ] Backend Swagger UI 可访问（http://localhost:8000/docs）
- [ ] Frontend 可访问（http://localhost:5173），展示基础布局
- [ ] Health check 端点返回正常
- [ ] Alembic migration 可正常执行

---

## 四、Phase 2 — 认证与用户系统

> **时间**：Week 2-4（约 10 个工作日）
> **依赖**：Phase 1 完成
> **目标**：用户可以注册、登录、管理 API Key，CLI 可配置认证

### 任务清单

#### 2.1 用户注册/登录 API

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 2.1.1 User SQLAlchemy Model | 1d | backend/app/models/user.py | 字段映射正确，含 password_hash、is_active |
| 2.1.2 User Migration | 0.25d | Alembic 迁移文件 | `alembic upgrade head` 后 users 表存在 |
| 2.1.3 User Schema | 0.5d | backend/app/schemas/user.py（RegisterRequest, LoginRequest, UserResponse, TokenResponse） | Pydantic 校验正确 |
| 2.1.4 密码哈希服务 | 0.5d | bcrypt 密码哈希 + 验证 | 明文密码不可逆存储 |
| 2.1.5 JWT Token 生成/验证 | 1d | access_token(15min) + refresh_token(7d) 生成与验证 | Token 正确编码/解码、过期处理 |
| 2.1.6 注册接口 | 0.5d | POST /api/v1/auth/register | 用户名+邮箱+密码 → 创建用户，返回 201 |
| 2.1.7 登录接口 | 0.5d | POST /api/v1/auth/login | 邮箱+密码 → 返回 access_token + Set-Cookie refresh_token |
| 2.1.8 Token 刷新接口 | 0.5d | POST /api/v1/auth/refresh | 携带 refresh_token cookie → 返回新 access_token |
| 2.1.9 登出接口 | 0.5d | DELETE /api/v1/auth/logout | 双 token 加入 Redis 黑名单，清除 Cookie |
| 2.1.10 Auth Service 封装 | 0.5d | backend/app/services/auth_service.py | 注册/登录/刷新/登出逻辑集中在 service 层 |

#### 2.2 API Key 管理

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 2.2.1 ApiKey Model + Migration | 0.5d | backend/app/models/api_key.py + 迁移文件 | api_keys 表存在，字段符合设计 |
| 2.2.2 API Key 生成逻辑 | 0.5d | `uk_<8位prefix><64位secret>` 生成 + SHA-256 哈希存储 | 创建时仅返回一次完整明文 |
| 2.2.3 API Key CRUD API | 1d | GET/POST/DELETE /api/v1/users/me/api-keys | 列表/创建/吊销功能完整 |
| 2.2.4 API Key Schema | 0.25d | ApiKeyCreateResponse（含完整明文）, ApiKeyListItem（仅前缀） | Schema 校验正确 |

#### 2.3 认证中间件

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 2.3.1 JWT 认证依赖 | 0.5d | get_current_user JWT 验证依赖注入 | 解析 Bearer Token → 返回 User |
| 2.3.2 API Key 认证依赖 | 0.5d | get_current_user_api_key 验证依赖注入 | 解析 API Key → SHA-256 验证 → 返回 User |
| 2.3.3 统一认证中间件 | 0.5d | 优先匹配 API Key → fallback JWT 的统一逻辑 | 两种认证方式无缝切换 |
| 2.3.4 Token 黑名单（Redis）| 0.5d | 登出/刷新时将旧 token 加入 Redis 黑名单，带 TTL | 黑名单中的 token 返回 401 |
| 2.3.5 用户偏好 Model + Migration | 0.5d | user_preferences 表 | 支持存储主题、语言、AI 模型偏好 |

#### 2.4 前端登录/注册页

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 2.4.1 LoginView 页面 | 1d | /auth/login 路由 + 登录表单 | 邮箱+密码登录，错误提示友好 |
| 2.4.2 RegisterView 页面 | 0.5d | /auth/register 路由 + 注册表单 | 用户名+邮箱+密码注册 |
| 2.4.3 Auth Store (Pinia) | 1d | stores/auth.ts（user, isAuthenticated, login, register, logout） | 登录状态持久化，刷新后保持 |
| 2.4.4 路由守卫 | 0.5d | 未登录自动跳转 /auth/login，登录后重定向回原页面 | 认证保护生效 |
| 2.4.5 Token 自动刷新 | 0.5d | API 客户端 401 拦截自动刷新 token | 用户无感知 token 续期 |

#### 2.5 CLI 配置命令

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 2.5.1 CLI 入口搭建 | 0.5d | backend/app/cli/main.py，click 入口 | `ureka --help` 显示命令列表 |
| 2.5.2 setup 命令 | 0.5d | `ureka setup` 交互式提示输入 Server URL + API Key | 配置写入 ~/.ureka/config |
| 2.5.3 API Client 封装 | 0.5d | backend/app/cli/utils.py，HTTP 请求客户端 | 携带 API Key 发送请求到 Server |
| 2.5.4 配置管理 | 0.25d | 读取/写入 ~/.ureka/config | 配置文件 JSON 格式存储 |

### Phase 2 交付验收

- [ ] 注册 → 登录 → 自动跳转笔记页 → 登出流程完整
- [ ] Token 过期后自动刷新，用户无感知
- [ ] Web 端可生成/查看/吊销 API Key
- [ ] CLI `ureka setup` 可完成配置
- [ ] 未登录访问受保护页面正确跳转到登录页

---

## 五、Phase 3 — 笔记核心 CRUD

> **时间**：Week 4-6（约 10 个工作日）
> **依赖**：Phase 2 完成
> **目标**：笔记增删改查全链路 + Markdown 编辑器

### 任务清单

#### 3.1 Note 数据模型

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 3.1.1 Note SQLAlchemy Model | 0.5d | backend/app/models/note.py | 字段完整：id, user_id, title, content_path, excerpt, word_count, category_id, is_pinned, is_archived, metadata(JSONB), timestamps |
| 3.1.2 Note Migration | 0.25d | Alembic 迁移文件 | notes 表创建 + user_id 索引 |
| 3.1.3 Note Schema | 0.5d | NoteCreate, NoteUpdate, NoteResponse, NoteListResponse | Pydantic 模型完整，含自动 excerpt 提取 |

#### 3.2 笔记 CRUD API

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 3.2.1 创建笔记 | 0.5d | POST /api/v1/notes | 创建 Markdown 文件 + 写入 DB，返回 201 |
| 3.2.2 查看笔记详情 | 0.5d | GET /api/v1/notes/{id} | 返回完整笔记（含内容、标签列表、链接列表）|
| 3.2.3 更新笔记 | 0.5d | PUT /api/v1/notes/{id} | 更新 Markdown 文件 + DB 元数据 |
| 3.2.4 删除笔记（软删除）| 0.5d | DELETE /api/v1/notes/{id} | 标记 deleted_at，不物理删除 |
| 3.2.5 笔记列表分页 | 1d | GET /api/v1/notes?page=&page_size=&sort=&filter= | 分页、排序（updated/created/title）、过滤（all/pinned/archived/category/tag） |
| 3.2.6 置顶/取消置顶 | 0.25d | POST /api/v1/notes/{id}/pin | is_pinned toggle |
| 3.2.7 归档/取消归档 | 0.25d | POST /api/v1/notes/{id}/archive | is_archived toggle |
| 3.2.8 Note Service 封装 | 1d | backend/app/services/note_service.py | 所有笔记业务逻辑在 service 层 |

#### 3.3 Markdown 文件存储

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 3.3.1 文件存储服务 | 0.5d | backend/app/services/file_storage.py | 读写 Markdown 文件到 /data/notes/{user_id}/{note_id}.md |
| 3.3.2 内容路径管理 | 0.25d | 创建/更新/删除文件与 DB 记录同步 | 文件操作出错不损坏 DB 记录 |
| 3.3.3 文件系统初始化 | 0.25d | 确保 /data/notes/ 目录结构存在 | 首次启动自动建目录 |

#### 3.4 前端笔记列表页

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 3.4.1 NoteListView 页面 | 1d | views/NoteListView.vue | 卡片网格布局，响应式 1-3 列 |
| 3.4.2 NoteCard 组件 | 1d | components/note/NoteCard.vue | 标题 + 摘要（2行截断）+ 标签 pills + 时间/字数 |
| 3.4.3 列表过滤/排序工具栏 | 0.5d | 全部/置顶切换 + 排序下拉 + 新建按钮 | 切换过滤/排序即时生效 |
| 3.4.4 分页组件 | 0.5d | components/common/Pagination.vue | 页码 + 上一页/下一页，符合设计规格 |
| 3.4.5 Notes Store (Pinia) | 0.5d | stores/notes.ts | 列表、当前笔记、过滤/排序状态管理 |

#### 3.5 前端编辑器

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 3.5.1 编辑器组件选型与集成 | 1d | Tiptap 或 Milkdown 集成到 Vue 3 | 基础编辑功能可用 |
| 3.5.2 标题输入区域 | 0.5d | 无边框标题输入框（28px/700） | placeholder 样式与设计一致 |
| 3.5.3 工具栏组件 | 1d | components/editor/Toolbar.vue | B/I/H1/H2/H3/code/link/image/quote/list |
| 3.5.4 Markdown 编辑区 | 1d | 正文编辑区，代码高亮，引用块样式 | 编辑体验流畅 |
| 3.5.5 Markdown 预览切换 | 0.5d | 编辑/预览双模式切换 | 预览渲染正确 |
| 3.5.6 右侧面板布局 | 0.5d | 标签选择器 + 分类选择器 + 附件列表 + 反向链接 + AI 灵感共振区域（占位）| 面板可折叠 |
| 3.5.7 NoteEditorView 页面 | 1d | views/NoteEditorView.vue，组合以上组件 | 创建/编辑笔记完整流程 |
| 3.5.8 自动保存草稿 | 0.5d | 编辑内容定时（每 30s）保存到 localStorage | 刷新页面后草稿恢复 |
| 3.5.9 Editor Store (Pinia) | 0.5d | stores/editor.ts | 编辑器状态、自动保存、dirty 标记 |

#### 3.6 CLI 笔记命令

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 3.6.1 `ureka new` 命令 | 0.5d | 创建笔记，支持 --tags, --category | CLI 创建笔记成功 |
| 3.6.2 `ureka edit` 命令 | 0.5d | 编辑笔记（打开 $EDITOR） | CLI 编辑并保存笔记 |

### Phase 3 交付验收

- [ ] 创建笔记 → 列表可见 → 编辑 → 保存 → 内容正确
- [ ] 卡片列表按时间/标题排序正确
- [ ] 置顶笔记排在最前
- [ ] Markdown 代码块语法高亮正常
- [ ] 编辑器草稿自动保存，刷新可恢复
- [ ] CLI `ureka new` 可创建笔记

---

## 六、Phase 4 — 标签与分类

> **时间**：Week 6-7（约 5 个工作日）
> **依赖**：Phase 3 完成
> **目标**：标签和分类的完整管理功能

### 任务清单

#### 4.1 标签数据模型

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 4.1.1 Tag Model + Migration | 0.5d | tags 表（id, user_id, name, color, description） | 表结构符合设计 |
| 4.1.2 NoteTag Model + Migration | 0.25d | note_tags 多对多关联表 | ON DELETE CASCADE 生效 |
| 4.1.3 Tag Schema | 0.25d | TagCreate, TagUpdate, TagResponse | Pydantic 校验 |

#### 4.2 标签 CRUD API

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 4.2.1 标签 CRUD | 0.5d | POST/GET/PUT/DELETE /api/v1/tags | 完整 CRUD + 用户隔离 |
| 4.2.2 按标签查笔记 | 0.5d | GET /api/v1/notes?tag_id=xxx | 笔记按标签过滤 |
| 4.2.3 笔记关联/取消标签 | 0.5d | POST/DELETE /api/v1/notes/{id}/tags | 创建/移除笔记标签关联 |
| 4.2.4 Tag Service | 0.25d | backend/app/services/tag_service.py | |

#### 4.3 分类数据模型与 API

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 4.3.1 Category Model + Migration | 0.5d | categories 表（含 parent_id 自引用、sort_order） | 无限层级支持 |
| 4.3.2 Category Schema | 0.25d | CategoryCreate, CategoryUpdate, CategoryTreeResponse | 递归子节点树结构 |
| 4.3.3 分类 CRUD API | 0.5d | POST/GET/PUT/DELETE /api/v1/categories | 树形读取，层级管理 |
| 4.3.4 分类排序 | 0.25d | 支持拖拽重排 sort_order | |

#### 4.4 前端标签/分类管理

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 4.4.1 TagManager 页面 | 0.5d | views/TagManagerView.vue | 标签列表 + 编辑弹窗 |
| 4.4.2 CategoryManager 页面 | 0.5d | views/CategoryManagerView.vue | 树形分类展示 + CRUD |
| 4.4.3 TagSelector 组件 | 0.25d | components/common/TagSelector.vue | 多选标签下拉，编辑器中使用 |
| 4.4.4 CategorySelector 组件 | 0.25d | components/common/CategorySelector.vue | 单选分类下拉/树选择器 |
| 4.4.5 Tags Store | 0.25d | stores/tags.ts | 标签列表缓存 |
| 4.4.6 Categories Store | 0.25d | stores/categories.ts | 分类树缓存 |

### Phase 4 交付验收

- [ ] 创建标签 → 关联笔记 → 按标签过滤笔记列表
- [ ] 创建多级分类 → 笔记归属分类 → 按分类浏览
- [ ] 编辑器内可添加/移除标签和选择分类

---

## 七、Phase 5 — 搜索系统

> **时间**：Week 7-8（约 5 个工作日）
> **依赖**：Phase 4 完成
> **目标**：全文搜索上线，支持中文

### 任务清单

#### 5.1 PostgreSQL 全文搜索

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 5.1.1 tsvector 生成策略 | 0.5d | 笔记 title + excerpt + content 合成 tsvector | 中文+英文混合搜索可用 |
| 5.1.2 GIN 索引创建 | 0.5d | idx_notes_fts GIN 索引 Migration | EXPLAIN ANALYZE 确认走索引 |
| 5.1.3 中文分词支持 | 1d | jieba 分词集成 / zhparser 扩展 | 中文关键词搜索准确 |
| 5.1.4 搜索权重配置 | 0.5d | title > excerpt > content 权重加权 | 标题匹配排前面 |

#### 5.2 搜索 API

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 5.2.1 全文搜索接口 | 0.5d | GET /api/v1/search?q=&type=fulltext | 返回匹配笔记列表 + 高亮片段 |
| 5.2.2 搜索 Service | 0.5d | backend/app/services/search_service.py | 全文搜索逻辑封装 |
| 5.2.3 搜索 Schema | 0.25d | SearchRequest, SearchResponse（含高亮 excerpt） | |

#### 5.3 前端搜索

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 5.3.1 GlobalSearchBar 弹层 | 1d | Ctrl+K 唤起搜索弹层，输入即时搜索 | 动画 + 键盘导航（↑↓Enter Esc） |
| 5.3.2 搜索结果展示 | 0.5d | 搜索结果列表，高亮匹配关键词 | 结果卡片含标题、摘要、标签、时间 |
| 5.3.3 Sidebar 搜索联动 | 0.25d | Sidebar 搜索框输入跳转搜索结果 | 搜索体验一致 |
| 5.3.4 Search Store | 0.25d | stores/search.ts | 搜索状态、搜索历史 |

#### 5.4 CLI 搜索命令

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 5.4.1 `ureka search` 命令 | 0.5d | `ureka search <query>` | CLI 搜索返回格式化列表 |

### Phase 5 交付验收

- [ ] 中文关键词搜索返回正确结果
- [ ] 搜索结果关联度高（标题匹配优先）
- [ ] Ctrl+K 搜索弹层体验流畅
- [ ] 搜索 keywords 高亮正确
- [ ] CLI 搜索命令可用

---

## 八、Phase 6 — 附件与每日笔记

> **时间**：Week 8-10（约 10 个工作日）
> **依赖**：Phase 5 完成
> **目标**：附件上传下载 + 每日笔记功能完整

### 任务清单

#### 6.1 附件数据模型与 API

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 6.1.1 Attachment Model + Migration | 0.5d | attachments 表（含 md5_hash 去重） | 表结构完整 |
| 6.1.2 Attachment Schema | 0.25d | AttachmentUploadResponse, AttachmentResponse | |
| 6.1.3 附件上传接口 | 1d | POST /api/v1/attachments | 文件存储到 /data/attachments/，限制类型和大小 |
| 6.1.4 附件下载接口 | 0.5d | GET /api/v1/attachments/{id}/download | 返回文件流，正确 Content-Type |
| 6.1.5 附件删除接口 | 0.25d | DELETE /api/v1/attachments/{id} | 文件 + DB 记录同步删除 |
| 6.1.6 附件列表/关联笔记 | 0.5d | GET /api/v1/attachments?note_id=xxx | 按笔记查询附件列表 |
| 6.1.7 文件存储服务扩展 | 0.5d | file_storage.py 扩展附件读写 | 目录结构 /data/attachments/{user_id}/{uuid}.ext |

#### 6.2 每日笔记 API

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 6.2.1 DailyNote Model + Migration | 0.5d | daily_notes 表（unique user_id+date） | 每天每个用户唯一一条 |
| 6.2.2 DailyNote Schema | 0.25d | DailyNoteCreate, DailyNoteResponse | |
| 6.2.3 每日笔记读写接口 | 0.5d | GET/POST /api/v1/daily?date=YYYY-MM-DD | 按日期获取或创建每日笔记 |
| 6.2.4 每日笔记列表接口 | 0.5d | GET /api/v1/daily/list?month=YYYY-MM | 某月有笔记的日期列表 |
| 6.2.5 Daily Service | 0.25d | backend/app/services/daily_service.py | |

#### 6.3 前端附件功能

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 6.3.1 图片上传（拖拽/粘贴）| 1d | 编辑器内拖拽或 Ctrl+V 粘贴图片自动上传 | 上传后自动插入 Markdown 图片语法 |
| 6.3.2 附件列表组件 | 0.5d | 编辑器右侧面板附件列表 | 显示文件名、大小、类型图标 |
| 6.3.3 附件删除确认 | 0.25d | 附件删除二次确认弹窗 | 删除确认后移除 |

#### 6.4 前端每日笔记页面

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 6.4.1 DailyNoteView 页面 | 1d | views/DailyNoteView.vue | 日期标题 + 编辑器 + AI 摘要占位 |
| 6.4.2 DateNavigator 组件 | 0.5d | components/daily/DateNavigator.vue | 前后日期翻页 + 日历跳转 |
| 6.4.3 月度日期指示器 | 0.5d | 当月有笔记的日期高亮标记 | 直观显示哪些日期有笔记 |

#### 6.5 CLI 每日笔记命令

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 6.5.1 `ureka daily` 命令 | 0.5d | `ureka daily [date]` | CLI 打开/创建每日笔记 |

### Phase 6 交付验收

- [ ] 图片拖拽/粘贴上传成功，自动插入编辑区
- [ ] 附件列表正确展示，可下载和删除
- [ ] 每日笔记按日期创建/查看正确
- [ ] 日期导航翻页流畅
- [ ] 月度日历正确标记有笔记的日期
- [ ] CLI `ureka daily` 命令可用

---

## 九、Phase 7 — 前端完善与 CLI 收尾

> **时间**：Week 10-12（约 10 个工作日）
> **依赖**：Phase 6 完成
> **目标**：UI 细节打磨、暗色模式、响应式适配、CLI 收尾

### 任务清单

#### 7.1 前端路由完善

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 7.1.1 SettingsView 页面 | 1d | 个人信息 + 偏好设置 + API Key 管理 + AI 配置 | 设置页功能完整 |
| 7.1.2 ImportManager 页面 | 0.5d | 导入记录列表 + 状态显示 | 页面可用 |
| 7.1.3 404 / 错误页面 | 0.25d | 友好的 404 页面 | 不存在的路由有引导 |
| 7.1.4 路由过渡动画 | 0.25d | 页面切换 fade/slide 过渡 | 体验流畅 |

#### 7.2 UI 细节完善

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 7.2.1 暗色模式实现 | 1d | CSS 变量切换 + 主题切换按钮 | Light/Dark 双主题完整 |
| 7.2.2 暗色模式持久化 | 0.25d | localStorage + 系统主题 auto 跟随 | 刷新保持，auto 正确跟随 |
| 7.2.3 响应式适配 | 1d | Mobile (<640px) + Tablet (640-1024px) 适配 | 移动端可用，sidebar overlay |
| 7.2.4 骨架屏组件 | 0.5d | Skeleton 组件（列表卡片、编辑区加载态） | 加载过程视觉友好 |
| 7.2.5 空状态组件 | 0.5d | EmptyState 组件（列表空、搜索无结果） | 有空状态引导文案和 CTA |
| 7.2.6 Toast 通知完善 | 0.25d | 全局 Toast 系统，支持 info/success/warning/error | 操作反馈统一 |
| 7.2.7 快捷键帮助面板 | 0.5d | `?` 触发热键面板，列出所有快捷键 | Ctrl+K/Ctrl+N/Ctrl+S/? 等 |
| 7.2.8 UI 一致性审查 | 1d | 按钮/卡片/间距/字重/阴影 统一审核 | 所有组件遵循 DESIGN.md Token |
| 7.2.9 加载/错误状态覆盖 | 0.5d | 所有页面 loading + error + empty 三态 | 边界状态覆盖完整 |

#### 7.3 CLI 收尾

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 7.3.1 `ureka serve` 命令 | 0.5d | 启动 Web 服务（uvicorn） | serve 启动后 Web 可访问 |
| 7.3.2 `ureka tags` / `ureka tags add` 命令 | 0.5d | 标签列表 + 创建 | CLI 管理标签 |
| 7.3.3 `ureka stats` 命令 | 0.5d | 知识库统计（笔记数、字数、标签云） | rich 表格美化输出 |
| 7.3.4 `ureka export` 命令 | 1d | Markdown 打包导出 / JSON 导出 | 导出文件完整可用 |
| 7.3.5 CLI TUI 主菜单 | 1d | `ureka`（无参数）交互式主菜单 | rich 渲染菜单，键盘导航 |
| 7.3.6 CLI 输出美化 | 0.5d | 统一 rich 表格/面板/颜色输出 | CLI 输出统一美观 |

#### 7.4 Settings 页面完善

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 7.4.1 个人信息编辑 | 0.5d | 修改头像、邮箱、密码 | 修改后即时生效 |
| 7.4.2 偏好设置 | 0.5d | AI 模型选择、语言、主题、每日发现开关 | 偏好保存后全局生效 |
| 7.4.3 API Key 管理面板 | 0.5d | Key 列表 + 创建（展示明文） + 吊销确认 | Key 管理功能完整 |

### Phase 7 交付验收

- [ ] Light/Dark 双主题切换流畅，所有组件颜色正确
- [ ] 移动端布局可用（sidebar overlay，卡片单列）
- [ ] 骨架屏和空状态在所有页面覆盖
- [ ] 快捷键帮助面板完整
- [ ] CLI TUI 主菜单可用
- [ ] `ureka export` 导出数据完整
- [ ] UI 一致性审查通过

---

## 十、Phase 8 — AI 与发现引擎

> **时间**：Week 12-18（约 20-25 个工作日）
> **依赖**：Phase 7 完成（MVP 稳定）
> **目标**：AI 核心功能上线——发现引擎、语义搜索、RAG 对话

### 任务清单

#### 8.1 Embedding Pipeline

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 8.1.1 NoteEmbedding Model + Migration | 0.5d | note_embeddings 表（pgvector vector(1536)） | IVFFlat 索引创建 |
| 8.1.2 pgvector 扩展启用 | 0.25d | CREATE EXTENSION vector Migration | pgvector 函数可用 |
| 8.1.3 AI Service 基础封装 | 1d | backend/app/services/ai_service.py | OpenAI + Ollama 双 provider 支持 |
| 8.1.4 文本分块服务 | 0.5d | 笔记内容按 CHUNK_SIZE 分块，含 overlap | 分块逻辑正确，不截断代码块 |
| 8.1.5 Embedding 生成服务 | 1d | 调用 embedding model → 向量存储到 pgvector | 1536 维向量正确写入 |
| 8.1.6 异步 Embedding Pipeline | 1d | 笔记创建/更新后触发异步 embedding 任务（BackgroundTasks/ Celery） | 笔记保存后 embedding 异步生成 |
| 8.1.7 Embedding 重新生成 | 0.5d | 支持全量/单个重新生成 embedding | 切换模型后可重建向量 |
| 8.1.8 AI 配置管理 | 0.5d | 支持环境变量 + 用户偏好动态切换 Provider/Model | 切换到 Ollama 无需重启 |

#### 8.2 语义搜索

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 8.2.1 语义搜索接口 | 0.5d | POST /api/v1/search/semantic | query → embedding → cosine 检索 → Top-K 返回 |
| 8.2.2 混合搜索融合 | 1d | 全文搜索 + 语义搜索结果融合排序（RRF/加权） | 混合搜索比单一搜索更准确 |
| 8.2.3 搜索 Service 扩展 | 0.5d | search_service.py 增加语义/混合搜索方法 | |

#### 8.3 发现引擎

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 8.3.1 Discovery Service 核心 | 1d | backend/app/services/discovery_service.py | 四种发现模式实现 |
| 8.3.2 时间衰减算法 | 0.5d | decay_score = base_score × e^(-λ × days)，λ 可配置 | 衰减曲线合理 |
| 8.3.3 今日重发现 API | 0.5d | GET /api/v1/discovery/rediscover | 返回 3-5 篇混合加权推荐笔记 |
| 8.3.4 灵感共振 API | 0.5d | GET /api/v1/discovery/resonate?note_id=xxx | 返回 Top-K 语义相似笔记（过滤 3 个月内） |
| 8.3.5 随机邂逅 API | 0.5d | GET /api/v1/discovery/random | 加权随机，旧笔记概率更高 |
| 8.3.6 多信号融合排序 | 1d | 向量相似度(cosine) + 标签共现(Jaccard) + 链接拓扑(bfs) 加权融合 | 融合排序优于单信号 |
| 8.3.7 标签共现计算 | 0.5d | Jaccard 相似度计算笔记标签重叠度 | 标签相似度正确 |
| 8.3.8 链接拓扑距离 | 0.5d | BFS 计算笔记在图中的最短路径距离 | 拓扑距离纳入排序信号 |

#### 8.4 RAG 对话

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 8.4.1 ChatSession/ChatMessage Model + Migration | 0.5d | chat_sessions + chat_messages 表 | 表结构完整 |
| 8.4.2 Chat Schema | 0.25d | ChatSessionCreate, ChatMessageResponse | |
| 8.4.3 对话 Session CRUD API | 0.5d | POST/GET/DELETE /api/v1/chat/sessions | 会话管理 |
| 8.4.4 RAG Pipeline 实现 | 1d | query→embedding→pgvector检索Top-K→拼接上下文→LLM生成 | RAG 回答引用笔记 |
| 8.4.5 WebSocket 流式对话 | 1d | WS /api/v1/chat/sessions/{id}/stream | 流式输出 Token，带引用标注 |
| 8.4.6 历史消息 API | 0.5d | GET /api/v1/chat/sessions/{id}/messages | 分页加载历史 |
| 8.4.7 AI 自动会话命名 | 0.5d | 首条消息后 AI 自动生成对话标题 | 标题有意义 |
| 8.4.8 Chat Service | 0.5d | backend/app/services/chat_service.py | |

#### 8.5 前端 DiscoveryWall（发现页）

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 8.5.1 DiscoveryWall 页面 | 1d | views/DiscoveryWallView.vue | 页面标题 + 副标题 + 三个区域 |
| 8.5.2 今日重发现卡片 | 1d | 左侧 amber 强调条 + 遗忘天数 + 标签 pills | 卡片视觉符合设计 |
| 8.5.3 灵感瀑布流 | 1d | Masonry 3 列不等高布局 + AI 摘要卡片 | 响应式自适应列数 |
| 8.5.4 随机邂逅卡片 | 1d | 独立 amber 边框 + 大引用文字 + "再来一页"按钮 | 点击按钮重新随机 |
| 8.5.5 Discovery Store | 0.5d | stores/discovery.ts | 发现页数据管理 |

#### 8.6 前端 Chat UI

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 8.6.1 ChatView 双栏布局 | 1d | 对话列表（左260px）+ 聊天区（右） | 激活对话切换 |
| 8.6.2 用户消息气泡 | 0.5d | 右对齐，bg 跟随主题 | 用户消息样式正确 |
| 8.6.3 AI 消息气泡 | 0.5d | 左对齐 + 引用笔记 pill badge | 引用可点击跳转 |
| 8.6.4 流式输出动画 | 0.5d | amber 脉冲点动画 + 逐 token 追加 | 流式体验好 |
| 8.6.5 消息输入框 | 0.5d | 底部固定输入框 + 发送按钮 | Enter 发送，空格不发送 |
| 8.6.6 Chat Store | 0.5d | stores/chat.ts + WebSocket 管理 | 连接/断开/重连逻辑 |
| 8.6.7 对话历史懒加载 | 0.5d | 滚动到顶部加载更早消息 | 无限滚动加载 |

#### 8.7 前端知识图谱

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 8.7.1 GraphView 页面 | 1d | D3.js/vis-network 力导向图 | 节点 + 连线渲染 |
| 8.7.2 图谱交互 | 1d | 缩放平移 + 节点拖拽 + 悬停放大 + 点击跳转 | 交互流畅 |
| 8.7.3 推荐关联虚线 | 0.5d | AI 推荐关联用虚线 + accent 色 | 视觉区分直接链接和推荐 |
| 8.7.4 图例和工具栏 | 0.5d | 活跃/归档颜色区分 + 图例 + 聚焦/重置按钮 | |

#### 8.8 CLI AI 命令

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 8.8.1 `ureka discover` 命令 | 0.25d | 随机邂逅一篇笔记 | CLI 输出格式化 |
| 8.8.2 `ureka rediscover` 命令 | 0.25d | 今日发现榜单 | |
| 8.8.3 `ureka ask` 命令 | 0.5d | 向知识库提问 | 流式输出回答 |

### Phase 8 交付验收

- [ ] 笔记创建后自动生成 embedding
- [ ] 语义搜索返回语义相关结果
- [ ] 发现页三区域（重发现/瀑布流/邂逅）均可用
- [ ] 编辑笔记时右侧「灵感共振」推荐相关笔记
- [ ] AI 对话框流式输出，引用笔记可点击
- [ ] 知识图谱交互式浏览
- [ ] CLI AI 命令可用

---

## 十一、Phase 9 — 测试、优化与上线

> **时间**：Week 18-20（约 10 个工作日）
> **依赖**：Phase 8 完成
> **目标**：测试覆盖达标、性能优化、文档完整、正式发布

### 任务清单

#### 9.1 后端测试

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 9.1.1 测试框架搭建 | 0.5d | pytest + pytest-asyncio + httpx | 测试可异步运行 |
| 9.1.2 数据库测试 Fixture | 0.5d | 测试数据库 + fixture 工厂函数 | 测试隔离，不污染开发数据 |
| 9.1.3 Auth API 测试 | 1d | 注册/登录/刷新/登出 测试用例 | 覆盖正常+异常路径 |
| 9.1.4 Notes API 测试 | 1d | CRUD + 分页 + 过滤 测试用例 | 覆盖率 > 80% |
| 9.1.5 Tags/Categories API 测试 | 0.5d | 标签分类 CRUD 测试用例 | |
| 9.1.6 Search API 测试 | 0.5d | 全文搜索 + 语义搜索测试 | |
| 9.1.7 Discovery API 测试 | 0.5d | 发现引擎各模式测试 | |
| 9.1.8 Service 层单元测试 | 1d | note_service, search_service, ai_service, discovery_service 单元测试 | 核心 service 覆盖率 > 85% |

#### 9.2 前端测试

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 9.2.1 组件测试框架搭建 | 0.5d | Vitest + Vue Test Utils | |
| 9.2.2 核心组件测试 | 1d | NoteCard, NoteEditor, SearchBar, DiscoveryCard | 关键组件有测试 |
| 9.2.3 Store 测试 | 0.5d | auth, notes, search stores 单元测试 | |

#### 9.3 性能优化

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 9.3.1 API 响应时间优化 | 1d | 数据库查询优化（N+1、懒加载） + Redis 缓存热点查询 | 95% API < 200ms |
| 9.3.2 搜索结果缓存 | 0.5d | 热门搜索词结果缓存 Redis（TTL 5min） | 重复搜索命中缓存 |
| 9.3.3 前端打包优化 | 0.5d | Vite code splitting + tree shaking + gzip | 首屏 JS < 300KB（gzip） |
| 9.3.4 图片懒加载 | 0.25d | 编辑器预览 + 附件列表图片懒加载 | |
| 9.3.5 数据库连接池调优 | 0.25d | pool_size + max_overflow 调优 | 并发下无连接超时 |
| 9.3.6 前端 Lighthouse 优化 | 0.5d | 性能/可访问性/SEO/最佳实践 >= 90 分 | Lighthouse 评分达标 |

#### 9.4 安全性加固

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 9.4.1 输入校验审查 | 0.5d | 所有 API 输入加 Pydantic 严格校验 | SQL 注入/XSS 防护 |
| 9.4.2 CORS 审查 | 0.25d | 限制允许域名白名单 | 跨域安全 |
| 9.4.3 速率限制 | 0.5d | 全局 + per-user 速率限制中间件 | 防止滥用 |
| 9.4.4 依赖安全扫描 | 0.25d | pip-audit + npm audit | 无已知高危漏洞 |
| 9.4.5 敏感信息检查 | 0.25d | 确保 .env、SECRET_KEY 等不进入 git | |

#### 9.5 文档完善

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 9.5.1 API 文档 | 0.5d | OpenAPI/Swagger 自动文档 + 补充描述和示例 | 文档完整可读 |
| 9.5.2 部署文档 | 1d | docs/deployment.md（生产环境部署指南） | 按文档可独立部署 |
| 9.5.3 用户手册 | 1d | docs/user-guide.md（功能介绍+截图+快捷键） | 新用户可自学使用 |
| 9.5.4 开发文档 | 0.5d | docs/development.md（开发环境搭建+架构说明） | 新开发者可快速上手 |
| 9.5.5 README 完善 | 0.5d | 项目介绍+快速开始+架构图+贡献指南 | |

#### 9.6 部署与发布

| 子任务 | 预估工时 | 产出 | 验收 |
|--------|---------|------|------|
| 9.6.1 生产 Docker Compose 配置 | 0.5d | docker-compose.prod.yml（含 Nginx/Caddy） | 生产环境一键部署 |
| 9.6.2 Nginx 反向代理配置 | 0.5d | nginx.conf 示例 | SSL 终止 + 静态文件 serve |
| 9.6.3 前端生产构建 | 0.25d | `npm run build` + Nginx 静态 server 或 FastAPI mount | 前端构建产物可部署 |
| 9.6.4 数据库备份脚本 | 0.5d | pg_dump + files tar 定时备份脚本 | 备份可恢复 |
| 9.6.5 CHANGELOG | 0.25d | 版本变更记录 | v1.0 变更记录完整 |
| 9.6.6 v1.0 Release | 0.5d | Git tag + Release notes + Docker image | 发布物可用 |

### Phase 9 交付验收

- [ ] 后端核心服务测试覆盖率 > 80%
- [ ] 95% API 响应时间 < 200ms
- [ ] Lighthouse 评分 ≥ 90
- [ ] 安全扫描无高危漏洞
- [ ] 四份文档齐全（API/部署/用户/开发）
- [ ] 生产环境 Docker Compose 一键部署通过
- [ ] v1.0 Git tag 发布

---

## 十二、团队与资源规划

### 12.1 团队配置（单人开发模式）

| 角色 | 职责 | 投入周期 |
|------|------|---------|
| 全栈开发（主）| 后端 API + 前端 UI + 数据库 + DevOps | Week 1-20 全程 |
| AI/搜索开发（辅）| AI Pipeline + 发现引擎 + 搜索系统 | Week 12-18 集中投入 |

### 12.2 工具与基础设施成本

| 项目 | 预估成本 | 说明 |
|------|---------|------|
| 开发机器 | 自有 | Mac/PC，16GB+ RAM |
| AI API（开发期）| ~$20-50/月 | OpenAI API 调用（embedding + chat） |
| 测试服务器 | $5-10/月 | 1 台轻量云服务器（2C4G） |
| 域名 | ~$10/年 | 可选 |

### 12.3 甘特图（简化）

```
          Week:  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18 19 20
Phase 1   ████████
Phase 2         ██████████
Phase 3                  ██████████
Phase 4                           ██████
Phase 5                                 ██████
Phase 6                                       ██████████
Phase 7                                                 ██████████
Phase 8                                                         ████████████████████
Phase 9                                                                           ██████████
```

---

## 十三、风险管理

### 13.1 风险矩阵

| # | 风险描述 | 概率 | 影响 | 等级 | 缓解措施 |
|---|---------|------|------|------|---------|
| R1 | AI API 调用成本超出预期 | 中 | 中 | **中** | 优先支持 Ollama 本地模型；embedding 批量处理；设置用量上限 |
| R2 | 中文分词搜索效果不佳 | 中 | 高 | **高** | 早期集成 jieba/zhparser 验证；备选方案 Elasticsearch |
| R3 | WebSocket 流式对话实现复杂 | 中 | 中 | **中** | 备选方案 SSE（Server-Sent Events）；预留开发时间 buffer |
| R4 | pgvector 检索性能随数据量下降 | 低 | 高 | **中** | 提前验证 IVFFlat 索引 + 定期 REINDEX；预留 Milvus/Qdrant 迁移方案 |
| R5 | 编辑器（Tiptap/Milkdown）集成遇到兼容性问题 | 中 | 中 | **中** | 先做 PoC 验证核心功能；备选方案 CodeMirror 6 + 自定义 Markdown 渲染 |
| R6 | 单人开发时间不足 | 高 | 高 | **高** | Phase 8（AI）标记为可推迟；MVP 先上线再迭代 |
| R7 | 前端状态管理复杂度失控 | 低 | 中 | **低** | Pinia 按模块拆分；严格 store 边界；避免跨 store 循环依赖 |
| R8 | 数据库迁移在生产环境出错 | 低 | 高 | **中** | Alembic 版本化；每次迁移先在 staging 验证；保留回滚脚本 |

### 13.2 MVP 范围冻结原则

1. AI 功能（Phase 8）仅在全链路稳定后才启动，不阻塞 MVP 交付
2. 若 MVP 阶段延迟，优先裁剪非核心功能（导入管理、TUI 主菜单、数据导出）
3. 核心路径（注册→登录→创建→编辑→搜索）优先级最高

---

## 十四、技术债务管理

### 14.1 已知技术债务点

| # | 债务项 | 优先级 | 计划偿还时间 | 说明 |
|---|-------|--------|-------------|------|
| TD1 | 前端 prototype 为原生 JS，需迁移到 Vue 3 | 高 | Phase 1-3 | 按 Vue 组件逐步重写 |
| TD2 | 笔记全文搜索初期用 tsvector + jieba | 中 | Phase 5 验证后决定 | 效果不佳则切换 Elasticsearch |
| TD3 | 异步 Embedding 初期用 BackgroundTasks | 低 | Phase 8 后期评估 | 量大时迁移 Celery/Redis Queue |
| TD4 | 文件存储在本地，未做分布式 | 低 | Phase 9 评估 | 单机场景本地足够；多机需 MinIO/S3 |
| TD5 | 初期未做 E2E 测试 | 中 | Phase 9 评估 | 核心流程补充 Playwright/Cypress 测试 |

### 14.2 代码规范

- **后端**: 遵循 PEP 8，使用 black + isort + mypy
- **前端**: ESLint + Prettier + Vue 3 官方风格指南
- **Git**: Conventional Commits（`feat:`, `fix:`, `docs:`, `refactor:` 等）
- **分支策略**: `main`（稳定） + `feat/xxx`（功能分支） + `fix/xxx`（修复分支）

---

## 十五、质量保证策略

### 15.1 测试金字塔

```
         ╱  E2E 测试 ╲          (Phase 9，核心流程)
        ╱─────────────╲
       ╱  集成测试      ╲        (API 集成测试，每 Phase)
      ╱─────────────────╲
     ╱   单元测试         ╲      (Service 层，持续进行)
    ╱───────────────────────╲
```

### 15.2 测试策略

| 层级 | 范围 | 覆盖率目标 | 工具 |
|------|------|-----------|------|
| 单元测试 | Service 层、工具函数 | ≥ 80% | pytest, vitest |
| API 集成测试 | 所有 API 端点 | 关键端点 100% | pytest + httpx |
| 组件测试 | 核心 UI 组件 | 关键组件 | Vitest + Vue Test Utils |
| E2E 测试 | 核心用户流程 | 5-8 条关键路径 | Playwright |
| 手动测试 | 每个 Phase 验收 | 按验收清单 | 手动走查 |

### 15.3 代码审查

- 每个功能分支合并前自审
- 关键模块（auth、AI pipeline）额外详细审查
- Phase 9 做一次全面代码审查

---

## 十六、部署与运维计划

### 16.1 目标部署架构（生产环境）

```
                     ┌─────────────┐
                     │   Nginx /   │
                     │   Caddy     │  (SSL termination + static files)
                     └──────┬──────┘
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
        ┌──────────┐ ┌──────────┐ ┌──────────┐
        │ Backend  │ │ Frontend │ │ Optional │
        │ :8000    │ │ Build    │ │ MinIO    │
        └────┬─────┘ └──────────┘ └──────────┘
             │
        ┌────┴────┐
        ▼         ▼
   ┌─────────┐ ┌─────────┐
   │PostgreSQL│ │  Redis  │
   │ :5432   │ │  :6379  │
   └─────────┘ └─────────┘
```

### 16.2 备份策略

| 备份对象 | 频率 | 方式 | 保留 |
|---------|------|------|------|
| PostgreSQL | 每天凌晨 3 点 | pg_dump | 最近 7 天 + 每周保留 4 周 |
| Markdown 文件 | 每天凌晨 4 点 | tar + gzip | 最近 7 天 + 每周保留 4 周 |
| 附件 | 每天凌晨 4 点 | tar + gzip | 最近 7 天 |

### 16.3 监控指标

| 指标 | 工具 | 阈值 |
|------|------|------|
| API 响应时间 | 应用日志 + Grafana（可选） | P95 < 500ms |
| 错误率 | 应用日志 | < 1% |
| 磁盘使用率 | 系统监控 | < 80% |
| DB 连接数 | PostgreSQL 监控 | < pool_size × 0.8 |
| AI API 调用量 | 应用日志 | 按预算限制 |

---

## 附录 A：开发环境快速启动

```bash
# 1. 克隆项目
git clone <repo-url> && cd ureka

# 2. 复制环境变量
cp .env.example .env

# 3. 启动所有服务
docker compose up -d

# 4. 运行数据库迁移
docker compose exec backend alembic upgrade head

# 5. 访问
# Web UI:   http://localhost:5173
# Swagger:  http://localhost:8000/docs

# 6. CLI（本地运行）
cd backend && pip install -e .
ureka setup
```

## 附录 B：关键决策记录（ADR）

| # | 决策 | 理由 | 日期 |
|---|------|------|------|
| 1 | 使用 pgvector 而非独立向量数据库 | 减少基础设施复杂度，统一 SQL 查询，单人项目运维负担小 | 2026-05-26 |
| 2 | Web 端 JWT + CLI 端 API Key 双认证 | Web 需要短会话安全，CLI 需要长期免交互认证 | 2026-05-26 |
| 3 | 笔记内容以 Markdown 文件落盘 + DB 元数据索引 | 保证数据可移植性（不被数据库锁死），同时享受 DB 检索能力 | 2026-05-26 |
| 4 | Vue 3 而非 React | 作者偏好 + 生态完整（Naive UI/Element Plus 原生支持） | 2026-05-26 |
| 5 | FastAPI 而非 Django | 异步原生、自动 API 文档、Python AI 生态无缝、轻量化 | 2026-05-26 |
| 6 | 先 MVP 后 AI | AI 开发周期长，先验证基础知识库可用性，降低整体风险 | 2026-05-30 |

---

> **文档状态**: 待评审 | **预计启动**: 2026-06-01 | **预计 v1.0 发布**: 2026-10-15
