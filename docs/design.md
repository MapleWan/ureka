# ureka — 产品概要 & 技术设计文档

> v0.1 | 2026-05-26

---

## 一、产品愿景

**ureka** 是一个面向开发者和知识工作者的个人知识库系统。名字取自阿基米德的「Eureka!（我找到了！）」，核心理念不是「存储」，而是「发现与重发现」——让沉淀的知识在你需要时主动浮现，让相隔数月甚至数年的笔记产生意料之外的共鸣。

### 一句话描述

> 以 Markdown 为基石，以 AI 为引擎的发现式个人知识库。

### 核心用户故事

1. 作为用户，我能快速记录想法、技术笔记、代码片段，支持 Markdown 和代码高亮
2. 作为用户，我录入的每一条知识都能被全文检索到，毫秒级返回结果
3. 作为用户，系统能根据我正在编辑的内容，自动推荐相关的历史笔记（即使我没主动加标签）
4. 作为用户，每天打开系统时能看到「今日发现」——AI 自动关联和总结的灵感卡片
5. 作为用户，我能通过自然语言向知识库提问，得到基于我个人笔记的回答
6. 作为用户，我可以用浏览器书签、RSS 订阅等方式自动将外部信息导入知识库

### 与传统笔记工具的核心差异

| 特性 | Notion | Obsidian | ureka |
|---|---|---|---|
| 存储格式 | 私有 | 本地 Markdown | Markdown 文件 + 数据库索引 |
| 发现机制 | 手动链接 | 双向链接 + 图谱 | AI 语义 + 时间衰减 + 随机邂逅 |
| 主动性 | 被动存储 | 被动关联 | **主动推荐、灵感共振、每日发现** |
| 搜索 | 关键词 | 关键词 | 关键词 + 向量语义混合搜索 |
| AI 深度 | 辅助写作 | 插件生态 | **原生 RAG、摘要、知识发现引擎** |

---

## 二、技术架构

### 2.1 整体架构图

```
┌─────────────────────────────────────────────────────┐
│                     Client Layer                     │
│  ┌──────────────┐  ┌─────────────────────────────┐  │
│  │   CLI Tool    │  │   Web UI (Vue3 + TS)        │  │
│  │   (click)     │  │   ┌──────────┐ ┌─────────┐ │  │
│  │               │  │   │ Note      │ │ Graph   │ │  │
│  │  new/search/  │  │   │ Editor    │ │ View    │ │  │
│  │  daily/import │  │   ├──────────┤ ├─────────┤ │  │
│  │  ask/discover │  │   │ Search    │ │ Chat UI │ │  │
│  │  serve/tags   │  │   │ Panel     │ │         │ │  │
│  └──────┬────────┘  │   └──────────┘ └─────────┘ │  │
│         │           └──────────────┬──────────────┘  │
│         │          HTTP/WebSocket  │                  │
└─────────┼──────────────────────────┼──────────────────┘
          │                          │
┌─────────┼──────────────────────────┼──────────────────┐
│         ▼                          ▼                  │
│                  API Layer (FastAPI)                   │
│  ┌─────────────────────────────────────────────────┐  │
│  │  REST API  │  WebSocket  │  Middleware          │  │
│  │  /notes    │  /ws/chat   │  Auth / RateLimit    │  │
│  │  /search   │             │  CORS / Logging      │  │
│  │  /tags     │             │                      │  │
│  └─────┬──────┴──────┬──────┴──────────────────────┘  │
│        │             │                                  │
│  ┌─────┼─────────────┼──────────────────────────────┐  │
│  │     ▼             ▼                              │  │
│  │              Service Layer                        │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────────────┐  │  │
│  │  │ Note     │ │ Search   │ │ AI Service        │  │  │
│  │  │ Service  │ │ Service  │ │ ┌──────────────┐ │  │  │
│  │  └──────────┘ └──────────┘ │ │ Embedding    │ │  │  │
│  │  ┌──────────┐ ┌──────────┐ │ │ Generation   │ │  │  │
│  │  │ Tag      │ │ Discovery│ │ ├──────────────┤ │  │  │
│  │  │ Service  │ │ Engine   │ │ │ Summarizer  │ │  │  │
│  │  └──────────┘ └──────────┘ │ ├──────────────┤ │  │  │
│  │  ┌──────────┐ ┌──────────┐ │ │ RAG Pipeline │ │  │  │
│  │  │ Import   │ │ File     │ │ └──────────────┘ │  │  │
│  │  │ Service  │ │ Storage  │ │                   │  │  │
│  │  └──────────┘ └──────────┘ └───────────────────┘  │  │
│  └──────────────────────────────────────────────────┘  │
│        │             │                                  │
│  ┌─────┼─────────────┼──────────────────────────────┐  │
│  │     ▼             ▼                              │  │
│  │              Data Layer                           │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────────────┐  │  │
│  │  │PostgreSQL│ │  Redis   │ │  File System     │  │  │
│  │  │+pgvector │ │ Session  │ │  /data/notes/    │  │  │
│  │  │+FTS      │ │ Cache    │ │  /data/attachments│  │  │
│  │  └──────────┘ └──────────┘ └──────────────────┘  │  │
│  └──────────────────────────────────────────────────┘  │
│                                                        │
└────────────────────────────────────────────────────────┘
```

### 2.2 技术选型理由

| 层次 | 选型 | 理由 |
|---|---|---|
| 后端框架 | FastAPI | 异步原生、自动 OpenAPI 文档、类型安全、Python AI 生态无缝 |
| ORM | SQLAlchemy 2.0 + asyncpg | 异步支持好，pgvector 和全文搜索扩展成熟 |
| 数据库 | PostgreSQL 16 | 内置全文搜索（tsvector）、pgvector 扩展、JSONB 灵活字段 |
| 缓存/会话 | Redis | JWT 黑名单、刷新令牌、速率限制、搜索结果缓存 |
| 向量数据库 | pgvector | 无需额外部署，SQL 统一查询，与业务数据 JOIN |
| 文件存储 | 本地文件系统 + 可选 MinIO/S3 | 个人部署场景优先本地，保留云扩展能力 |
| AI 模型 | OpenAI API / 本地 Ollama | 支持切换，embedding 和 chat 可独立配置 |
| 前端框架 | Vue 3 + Composition API | 响应式、生态丰富、适合单页应用 |
| 构建工具 | Vite | 极速 HMR、TS 原生支持 |
| UI 组件库 | Naive UI / Element Plus | 成熟 Vue3 组件库，支持暗色模式 |
| 编辑器 | Tiptap / Milkdown | 所见即所得 + Markdown 双模式，插件架构 |
| 图谱可视化 | D3.js / vis-network | 笔记关联图谱 |
| CLI | click + rich | Python 原生，终端美化 |
| 容器化 | Docker Compose | 一键部署 PostgreSQL + Redis + 应用 |

---

## 三、数据库设计

### 3.1 ER 图（核心实体关系）

```
User ──1:N──▶ Note ──M:N──▶ Tag
  │              │
  │              ├── 1:N ──▶ NoteLink (内部双向链接)
  │              ├── 1:N ──▶ NoteEmbedding (pgvector)
  │              ├── 1:N ──▶ Attachment
  │              └── 1:N ──▶ Revision (历史版本)
  │
  ├── 1:N ──▶ Category (层级分类)
  ├── 1:N ──▶ DailyNote
  ├── 1:N ──▶ ImportRecord
  ├── 1:N ──▶ ChatSession ── 1:N ──▶ ChatMessage
  ├── 1:N ──▶ ApiKey
  │
  └── 1:1 ──▶ UserPreference
```

### 3.2 核心表设计

#### users

| 列名 | 类型 | 说明 |
|---|---|---|
| id | UUID PK | |
| username | VARCHAR(50) UNIQUE | 登录名 |
| email | VARCHAR(255) UNIQUE | |
| password_hash | VARCHAR(255) | bcrypt |
| avatar_url | VARCHAR(500) | |
| is_active | BOOLEAN | 软禁用 |
| created_at | TIMESTAMPTZ | |
| updated_at | TIMESTAMPTZ | |

#### notes

| 列名 | 类型 | 说明 |
|---|---|---|
| id | UUID PK | |
| user_id | UUID FK → users | |
| title | VARCHAR(500) | |
| content_path | VARCHAR(1000) | 对应 Markdown 文件路径 |
| excerpt | TEXT | 前 200 字自动提取 |
| word_count | INTEGER | |
| category_id | UUID FK → categories (nullable) | |
| is_pinned | BOOLEAN | 置顶 |
| is_archived | BOOLEAN | 归档 |
| metadata | JSONB | 自定义元数据 |
| created_at | TIMESTAMPTZ | |
| updated_at | TIMESTAMPTZ | |
| last_viewed_at | TIMESTAMPTZ | 用于时间衰减推荐 |

索引：
- `idx_notes_user_id` ON user_id
- `idx_notes_fts` GIN 全文搜索索引 on (title, excerpt, content tsvector)
- `idx_notes_updated` ON updated_at DESC

#### tags

| 列名 | 类型 | 说明 |
|---|---|---|
| id | UUID PK | |
| user_id | UUID FK → users | 标签是用户私有的 |
| name | VARCHAR(100) | |
| color | VARCHAR(7) | hex 色值 |
| description | TEXT | |
| created_at | TIMESTAMPTZ | |

UNIQUE(user_id, name)

#### note_tags（多对多）

| 列名 | 类型 |
|---|---|
| note_id | UUID FK → notes ON DELETE CASCADE |
| tag_id | UUID FK → tags ON DELETE CASCADE |

PK(note_id, tag_id)

#### categories（层级分类）

| 列名 | 类型 | 说明 |
|---|---|---|
| id | UUID PK | |
| user_id | UUID FK → users | |
| name | VARCHAR(200) | |
| parent_id | UUID FK → categories (nullable) | 支持无限层级 |
| sort_order | INTEGER | |
| created_at | TIMESTAMPTZ | |

#### daily_notes

| 列名 | 类型 | 说明 |
|---|---|---|
| id | UUID PK | |
| user_id | UUID FK → users | |
| date | DATE | 唯一日期 |
| content_path | VARCHAR(1000) | |
| ai_summary | TEXT | AI 生成摘要 |
| mood | VARCHAR(50) | 可选心情标记 |
| created_at | TIMESTAMPTZ | |

UNIQUE(user_id, date)

#### attachments

| 列名 | 类型 | 说明 |
|---|---|---|
| id | UUID PK | |
| user_id | UUID FK → users | |
| note_id | UUID FK → notes (nullable) | 可独立存储 |
| filename | VARCHAR(500) | 原始文件名 |
| storage_path | VARCHAR(1000) | 实际存储路径 |
| mime_type | VARCHAR(200) | |
| size_bytes | BIGINT | |
| md5_hash | VARCHAR(32) | 去重 |
| created_at | TIMESTAMPTZ | |

#### note_links（笔记间双向链接）

| 列名 | 类型 | 说明 |
|---|---|---|
| id | UUID PK | |
| source_note_id | UUID FK → notes | |
| target_note_id | UUID FK → notes | |
| link_text | VARCHAR(500) | wiki link 文本 |
| context_snippet | TEXT | 链接周围上下文（用于图谱展示） |
| created_at | TIMESTAMPTZ | |

#### note_embeddings（pgvector 向量存储）

| 列名 | 类型 | 说明 |
|---|---|---|
| id | UUID PK | |
| note_id | UUID FK → notes ON DELETE CASCADE | |
| chunk_index | INTEGER | 长笔记分块索引 |
| chunk_text | TEXT | 原文片段 |
| embedding | vector(1536) | OpenAI text-embedding-3-small |
| model_name | VARCHAR(100) | 记录使用的模型 |
| created_at | TIMESTAMPTZ | |

索引：IVFFlat on embedding（支持余弦相似度检索）

#### chat_sessions

| 列名 | 类型 | 说明 |
|---|---|---|
| id | UUID PK | |
| user_id | UUID FK → users | |
| title | VARCHAR(500) | AI 自动命名 |
| context_note_ids | UUID[] | 当前会话引用的笔记 |
| created_at | TIMESTAMPTZ | |
| updated_at | TIMESTAMPTZ | |

#### chat_messages

| 列名 | 类型 | 说明 |
|---|---|---|
| id | UUID PK | |
| session_id | UUID FK → chat_sessions | |
| role | VARCHAR(20) | user / assistant / system |
| content | TEXT | |
| referenced_note_ids | UUID[] | 回答引用的笔记 |
| token_count | INTEGER | |
| created_at | TIMESTAMPTZ | |

#### api_keys（CLI / 第三方集成认证）

| 列名 | 类型 | 说明 |
|---|---|---|
| id | UUID PK | |
| user_id | UUID FK → users | |
| name | VARCHAR(200) | 用途标识（如 "MacBook CLI"、"CI Pipeline"） |
| key_hash | VARCHAR(255) | SHA-256(前 4 位 + key) 存储，仅创建时返回明文 |
| key_prefix | VARCHAR(8) | 前 8 位明文，用于 UI 中辨识（如 "uk_Ab3x..."） |
| last_used_at | TIMESTAMPTZ | |
| expires_at | TIMESTAMPTZ (nullable) | 过期时间，为空则永不过期 |
| is_active | BOOLEAN | 可随时吊销 |
| created_at | TIMESTAMPTZ | |

索引：UNIQUE(user_id, key_prefix)

#### import_records

| 列名 | 类型 | 说明 |
|---|---|---|
| id | UUID PK | |
| user_id | UUID FK → users | |
| source_type | VARCHAR(50) | rss / bookmark / webpage / api |
| source_url | TEXT | |
| source_title | VARCHAR(500) | |
| target_note_id | UUID FK → notes (nullable) | |
| status | VARCHAR(50) | pending / processing / success / failed |
| error_message | TEXT | |
| created_at | TIMESTAMPTZ | |
| completed_at | TIMESTAMPTZ | |

#### user_preferences

| 列名 | 类型 | 说明 |
|---|---|---|
| user_id | UUID PK FK → users | |
| default_ai_model | VARCHAR(100) | |
| language | VARCHAR(10) | zh-CN / en-US |
| theme | VARCHAR(20) | light / dark / auto |
| daily_discovery_enabled | BOOLEAN | 是否推送每日发现 |
| settings | JSONB | 扩展设置 |

---

## 四、API 设计概要

### 4.1 接口分类

| 模块 | 路径前缀 | 说明 |
|---|---|---|
| 认证 | `/api/v1/auth` | 注册、登录、刷新令牌、注销 |
| 用户 | `/api/v1/users` | 个人信息、偏好设置、API Key 管理 |
| 认证 | `/api/v1/auth` | 注册、登录、刷新令牌、注销（Web 端短会话） |
| 笔记 | `/api/v1/notes` | CRUD、置顶、归档、批量操作 |
| 搜索 | `/api/v1/search` | 全文搜索、语义搜索、混合搜索 |
| 标签 | `/api/v1/tags` | CRUD、按标签查询笔记 |
| 分类 | `/api/v1/categories` | 层级 CRUD |
| 附件 | `/api/v1/attachments` | 上传、下载、删除、关联 |
| 每日笔记 | `/api/v1/daily` | 按日期读写 |
| 发现 | `/api/v1/discovery` | 推荐、随机邂逅、灵感共振 |
| 导入 | `/api/v1/imports` | URL/RSS/书签导入 |
| AI 对话 | `/api/v1/chat` | 会话管理 + WebSocket 流式响应 |
| 链接 | `/api/v1/links` | 笔记间链接关系 |

### 4.2 关键接口示例

```
POST   /api/v1/auth/register         # 注册
POST   /api/v1/auth/login            # 登录，返回 access + refresh token（Web 端）
POST   /api/v1/auth/refresh          # 刷新 access token
DELETE /api/v1/auth/logout           # 注销（token 加入 Redis 黑名单）

GET    /api/v1/users/me/api-keys     # 列出我的 API Keys
POST   /api/v1/users/me/api-keys     # 创建 API Key（返回完整明文，仅此一次）
DELETE /api/v1/users/me/api-keys/{id}# 吊销 API Key

GET    /api/v1/notes                 # 列表（分页、排序、过滤）
POST   /api/v1/notes                 # 创建（生成 Markdown 文件 + 写 DB）
GET    /api/v1/notes/{id}            # 详情（含标签、链接）
PUT    /api/v1/notes/{id}            # 更新（触发 embedding 重新生成）
DELETE /api/v1/notes/{id}            # 软删除到回收站

GET    /api/v1/search?q=全文搜索&type=hybrid   # 混合搜索
POST   /api/v1/search/semantic       # 语义搜索（接收自然语言）

GET    /api/v1/discovery/rediscover  # 今日重发现（基于时间衰减 + 相关性）
GET    /api/v1/discovery/resonate?note_id=xxx  # 灵感共振（当前笔记的关联推荐）
GET    /api/v1/discovery/random      # 随机邂逅（加权随机）

POST   /api/v1/imports/webpage       # 导入网页内容
POST   /api/v1/imports/rss           # 添加 RSS 订阅源

POST   /api/v1/chat/sessions         # 创建对话
WS     /api/v1/chat/sessions/{id}/stream   # 流式对话
GET    /api/v1/chat/sessions/{id}/messages  # 历史消息
```

### 4.3 认证方案

系统同时支持两种认证方式，根据客户端场景选择：

**A. Web 端 — JWT（access + refresh token）**

适用于浏览器会话，短生命周期，自动刷新。

```
┌──────────┐                              ┌──────────┐
│  Browser │                              │  Server  │
└────┬─────┘                              └────┬─────┘
     │  login(username, password)              │
     │────────────────────────────────────────▶│
     │  { access_token(15min),                 │
     │    refresh_token(7d, httpOnly cookie) } │
     │◀────────────────────────────────────────│
     │  API 请求 (Cookie / Bearer)             │
     │────────────────────────────────────────▶│
     │  access_token 过期 → 自动 refresh       │
     │  登出 → 双 token 加入 Redis 黑名单       │
```

**B. CLI / 第三方 — API Key**

适用于 CLI 工具、CI/CD、自动化脚本，长期有效，可独立吊销。

```
┌──────────────────────────────────────────────────┐
│              首次配置（在 Web UI 完成）             │
│                                                   │
│  用户登录 Web → Settings → API Keys → "生成"      │
│  复制: uk_Ab3xK9m...xxxx（仅显示一次）            │
│                                                   │
│  $ ureka config set server.url http://...         │
│  $ ureka config set api.key uk_Ab3xK9m...xxxx    │
│  ✓ Authenticated as @maplewan                     │
└──────────────────────────────────────────────────┘

后续所有 CLI 请求：
  Authorization: Bearer uk_Ab3xK9m...xxxx

Server 端验证：
  1. 提取 prefix（前 8 位）→ 查 api_keys 表
  2. SHA-256(prefix + key) == key_hash → 验证通过
  3. 更新 last_used_at，关联 user
  4. API Key 被吊销 / 过期 → 401

API Key 格式：
  uk_XXXXXXXX ... 64位随机字符
  ├─ prefix（8位）  └─ secret（可辨识 + 足够熵）
```

两种认证方式在 Server 端统一处理：中间件先检查请求头，优先匹配 API Key，再 fallback 到 JWT。

---

## 五、前端设计

### 5.0 设计系统（基于 Notion 风格）

整体设计遵循 Notion 的温暖极简主义，完整 DESIGN.md 位于项目根目录。核心设计决策：

| 要素 | 取值 | 说明 |
|---|---|---|
| **品牌色** | 发现琥珀 `#e5a024` | 取代 Notion 蓝，象征「ureka 瞬间」——知识发现的火花 |
| **页面背景** | 暖白 `#f6f5f4` | Notion 标志性的温暖中性底色，带有微黄棕底调 |
| **卡片表面** | 纯白 `#ffffff` | 编辑器、笔记卡片在暖白背景上轻微浮起 |
| **主文字** | `rgba(0,0,0,0.95)` | 95% 黑，避免刺眼，保证可读舒适 |
| **次级文字** | 暖灰 `#615d59` | 摘要、描述、元数据的层次表达 |
| **弱化文字** | `#a39e98` | 时间戳、占位符、禁用态 |
| **边框** | `1px solid rgba(0,0,0,0.1)` | whisper-weight，仅提供暗示性分隔 |
| **标签** | pill 9999px 圆角，琥珀底色 `#fef8ee` | AI 标签为紫色变体 `#f8f0ff` |
| **阴影** | 4-5 层叠加，单层透明度 ≤0.05 | 自然光感而非计算机生成的硬阴影 |
| **字体** | Inter | 四档字重 400/500/600/700 |
| **间距基准** | 8px | 有机非刚性尺度 |
| **焦点环** | `3px rgba(229,160,36,0.15)` | 所有可交互元素 |

### 5.1 布局外壳

```
┌─────────────────────────────────────────────────────────────┐
│  Header (h:56px, bg:#ffffff)                                │
│  border-bottom: 1px solid rgba(0,0,0,0.08)                  │
│  ┌──────────┐ ┌──────────────────────────┐ ┌─────────────┐ │
│  │ ≡ Logo   │ │  🔍 GlobalSearchBar      │ │  + New  👤  │ │
│  │          │ │  bg:#f6f5f4, border 1px  │ │  琥珀按钮    │ │
│  │          │ │  rgba(0,0,0,0.1), r:6px  │ │             │ │
│  └──────────┘ └──────────────────────────┘ └─────────────┘ │
├─────────────────────────────────────────────────────────────┤
│ Sidebar(w:260)         │  Main Content Area                 │
│ bg:#f6f5f4             │  bg:#f6f5f4                        │
│ border-r:1px solid     │                                    │
│   rgba(0,0,0,0.08)     │                                    │
│                         │                                    │
│ ┌─────────────────┐    │                                    │
│ │ Search Bar      │    │                                    │
│ └─────────────────┘    │                                    │
│ ┌─────────────────┐    │                                    │
│ │ 📝 全部笔记     │◀───│── active: bg rgba(229,160,36,0.08) │
│ │    (active)     │    │           border-l:3px #e5a024     │
│ ├─────────────────┤    │                                    │
│ │ 📅 每日笔记     │    │  路由匹配的视图渲染区域              │
│ │ 🏷️  标签管理    │    │                                    │
│ │ 📁 分类目录     │    │                                    │
│ ├─────────────────┤    │                                    │
│ │ 💡 今日发现     │    │                                    │
│ │ 🤖 AI 对话      │    │                                    │
│ │ 📥 导入管理     │    │                                    │
│ ├─────────────────┤    │                                    │
│ │ ⚙️  设置         │    │                                    │
│ └─────────────────┘    │                                    │
│ ┌─────────────────┐    │                                    │
│ │ 标签云 (折叠)   │    │                                    │
│ │ pill badges     │    │                                    │
│ └─────────────────┘    │                                    │
└─────────────────────────────────────────────────────────────┘
```

**设计规格**：
- Header: `bg:#ffffff`, `h:56px`, `border-bottom: 1px solid rgba(0,0,0,0.08)`
- Sidebar: `w:260px` 可折叠, `bg:#f6f5f4`, `border-right: 1px solid rgba(0,0,0,0.08)`
- 导航项: `h:36px`, 文字 `16px/500 Inter`, 颜色 `rgba(0,0,0,0.95)`
- 导航激活态: `bg:rgba(229,160,36,0.08)`, 左侧 `3px solid #e5a024` 指示条
- 主内容区: `bg:#f6f5f4`, `p:24px`, `max-width:1200px` 居中
- 全局搜索: `Ctrl+K` 唤起弹层, 搜索框 `bg:#f6f5f4`, `r:6px`, placeholder `#a39e98`
- 新建按钮: `bg:#e5a024`, 白字, `r:6px`, `8px 20px`, hover `#d4941a`

### 5.2 笔记列表页

```
┌─────────────────────────────────────────────────────────┐
│  全部笔记                    [排序 ▾] [标签过滤 ▾]      │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │ NoteCard                                         │  │
│  │ bg:#ffffff, border:1px rgba(0,0,0,0.08), r:10px  │  │
│  │ shadow:4层卡片阴影, p:16px 20px                   │  │
│  │                                                    │  │
│  │  PostgreSQL 全文搜索优化          🏷️ PostgreSQL  │  │
│  │  h1:22px/700,-0.25px             🏷️ 数据库      │  │
│  │                                    (pill:#fef8ee)  │  │
│  │  总结 PostgreSQL tsvector 和      2024-06-15      │  │
│  │  pg_trgm 的使用经验...            2 min read      │  │
│  │  p:16px/400,#615d59,clamp:2                       │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌─────────────────┐  ┌─────────────────┐              │
│  │ NoteCard        │  │ NoteCard        │              │
│  └─────────────────┘  └─────────────────┘              │
│                                                         │
│  ← 1 2 3 ... 10 →                                      │
└─────────────────────────────────────────────────────────┘
```

**设计规格**：
- 页面顶栏: `h:48px`, 标题 `22px/700 Inter`, letter-spacing `-0.25px`
- 卡片网格: 响应式 `1-3列`, gap `16px`
- NoteCard: `bg:#ffffff`, `border:1px solid rgba(0,0,0,0.08)`, `r:10px`
- Card 阴影: `rgba(0,0,0,0.04) 0px 4px 18px`（4层堆叠，最大不透明度0.04）
- 笔记标题: `22px/700 Inter`, letter-spacing `-0.25px`, color `rgba(0,0,0,0.95)`
- 摘要: `16px/400 Inter`, color `#615d59`, 2行clamp, line-height `1.50`
- 标签pill: `2px 8px`, `r:9999px`, `bg:#fef8ee`, `text:#c4881b`, `12px/600`, letter-spacing `0.125px`
- 元数据: `14px/400`, color `#a39e98`, 显示日期和字数
- Hover: 阴影加深 + border 微暗

### 5.3 笔记编辑器

```
┌─────────────────────────────────────────────────────────┐
│  编辑笔记                                  [保存] [•••] │
│  bg:#ffffff, shadow:5层深阴影, r:8px                    │
│  max-width:800px, mx:auto, mt:24px                      │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │ Title (无边框输入框)                               │  │
│  │ font:28px/700 Inter, letter-spacing:-0.5px       │  │
│  │ color:rgba(0,0,0,0.95), placeholder:#a39e98      │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │ [B] [I] [H] [```] [🔗] [📎] | [🏷️] [预览]       │  │
│  │ toolbar: ghost按钮组, gap:4px, h:36px             │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │                                                    │  │
│  │  正文编辑区 (Milkdown/Tiptap)                       │  │
│  │  font:16px/400 Inter, line-height:1.70            │  │
│  │  code: JetBrains Mono 14px, bg:#f6f5f4            │  │
│  │  blockquote: border-left 3px #e5a024              │  │
│  │  link: color #e5a024, underline-on-hover          │  │
│  │                                                    │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  右侧面板 (可折叠):                                     │
│  ┌─────────────────┐                                   │
│  │ 🏷️  标签          │                                   │
│  │ [PostgreSQL] [×] │  pill badge with remove          │
│  │ [+ 添加标签]     │                                   │
│  ├─────────────────┤                                   │
│  │ 📁 分类: 技术笔记 │                                   │
│  ├─────────────────┤                                   │
│  │ 📎 附件 (3)      │                                   │
│  │ ┌─────────────┐ │                                   │
│  │ │ query-plan   │ │                                   │
│  │ │ .png  240KB │ │                                   │
│  │ └─────────────┘ │                                   │
│  ├─────────────────┤                                   │
│  │ 🔗 反向链接 (2)  │                                   │
│  │ → 数据库索引笔记  │                                   │
│  │ → 性能调优笔记    │                                   │
│  ├─────────────────┤                                   │
│  │ 💡 AI 灵感共振    │  bg:amber tint                  │
│  │ ┌─────────────┐ │                                   │
│  │ │ Redis 缓存   │ │  推荐阅读: 相关度 92%            │
│  │ │ 策略笔记      │ │                                   │
│  │ └─────────────┘ │                                   │
│  └─────────────────┘                                   │
└─────────────────────────────────────────────────────────┘
```

**设计规格**：
- 编辑器卡片: `bg:#ffffff`, `shadow:5层深阴影`(max opacity 0.05, 52px blur), `r:8px`, `max-width:800px` 居中
- 标题输入: 无边框, `28px/700 Inter`, letter-spacing `-0.5px`, placeholder `#a39e98`
- 工具栏: ghost按钮 `h:36px`, hover `bg:rgba(0,0,0,0.05)`, `r:6px`, `gap:4px`
- 正文: `16px/400 Inter`, line-height `1.70`
- 代码块: `JetBrains Mono 14px`, `bg:#f6f5f4`, `r:8px`, `p:16px`, `border:1px rgba(0,0,0,0.08)`
- 引用块: `border-left:3px #e5a024`, `pl:16px`, `color:#615d59`
- 链接: `color:#e5a024`, hover underline
- 右侧面板: `w:260px`, 可折叠, 胶囊标签带 × 删除按钮
- AI 灵感共振: 琥珀底色 `bg:rgba(229,160,36,0.04)`, 标题带琥珀点装饰

### 5.4 发现页 (Discovery Wall)

ureka 的核心灵魂页面，是「Eureka!」体验的集中表达。

```
┌─────────────────────────────────────────────────────────┐
│  💡 今日发现                2026-05-27                   │
│  h1:40px/700, letter-spacing:-0.75px                    │
│  sub:16px/400,#615d59  "基于你的知识库，为你重新连接灵感"│
│                                                         │
│  ┌──────────────────────┐  ┌──────────────────────┐    │
│  │ 🔄 今日重发现         │  │ 🔄 今日重发现         │    │
│  │ bg:#ffffff, r:12px   │  │                      │    │
│  │ accent-left:3px amber│  │ Redis 集群配置笔记    │    │
│  │                      │  │ 上次查看: 47天前      │    │
│  │ Docker 网络调试笔记   │  │ 🏷️ Redis 🏷️ 运维    │    │
│  │ 上次查看: 89天前      │  │                      │    │
│  │ 🏷️ Docker 🏷️ 网络   │  │ p:16px/400,#615d59   │    │
│  └──────────────────────┘  └──────────────────────┘    │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │ ✨ 灵感瀑布流 (Masonry)                            │  │
│  │                                                    │  │
│  │ ┌──────────┐ ┌──────────┐ ┌──────────┐           │  │
│  │ │ AI 摘要   │ │ AI 摘要   │ │ AI 摘要   │           │  │
│  │ │ 本周你深  │ │ PostgreSQL│ │ 你的笔记  │           │  │
│  │ │ 入研究了  │ │ 与 Redis  │ │ 中反复出  │           │  │
│  │ │ 数据持久  │ │ 被你作为  │ │ 现"性能"  │           │  │
│  │ │ 化主题... │ │ 核心组合  │ │ 关键词... │           │  │
│  │ └──────────┘ └──────────┘ └──────────┘           │  │
│  └──────────────────────────────────────────────────┘  │
│                                                         │
│  ┌──────────────────────────────────────────────────┐  │
│  │ 🎲 随机邂逅                          [再来一页]   │  │
│  │ bg:#ffffff, accent border:3px amber, r:12px      │  │
│  │                                                    │  │
│  │     "数据库连接池的大小取决于..."                    │  │
│  │     ← 2023年3月 · 3年前记的 · 最近从未打开         │  │
│  │     一条被你遗忘的笔记，也许今天能派上用场           │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

**设计规格**：
- 页面标题: `40px/700 Inter`, letter-spacing `-0.75px`, 琥珀点装饰前缀
- 副标题: `16px/400 Inter`, color `#615d59`
- 今日重发现卡片: `bg:#ffffff`, `r:12px`, 左侧 `3px solid #e5a024` 强调条, `shadow:4层卡片阴影`
- 卡片标题: `22px/700`, letter-spacing `-0.25px`
- 遗忘天数角标: `12px/600`, color `#a39e98`, 可附带时间衰减可视化指示器
- 灵感瀑布流: 3列不等高 Masonry 布局, 卡片 `r:10px`, 内嵌 AI 生成摘要
- 随机邂逅卡片: 独立琥珀强调边框, 大引用文字 `20px/400 Inter italic`, color `#615d59`, 左下角显示笔记时间和遗忘天数
- "再来一页"按钮: ghost样式 `bg:rgba(0,0,0,0.05)`, 触发重新随机

### 5.5 AI 对话

```
┌─────────────────────────────────────────────────────────┐
│  🤖 AI 对话                          [+ 新建对话]       │
│                                                         │
│  ┌─ 对话列表(w:260) ─┐  ┌─ 对话内容区 ───────────────┐ │
│  │                    │  │                              │ │
│  │ ┌────────────────┐ │  │  ┌──────────────────────┐  │ │
│  │ │ 数据库优化问答  │◀──│  │ 用户消息              │  │ │
│  │ │ (active)       │ │  │  bg:#f6f5f4, r:8px     │  │ │
│  │ │ 3小时前        │ │  │  right-aligned         │  │ │
│  │ └────────────────┘ │  │  "PostgreSQL 的            │  │ │
│  │ ┌────────────────┐ │  │   connection pool          │  │ │
│  │ │ Docker 部署问题 │ │  │   最佳实践是什么？"         │  │ │
│  │ │ 2天前          │ │  └──────────────────────┘  │  │ │
│  │ └────────────────┘ │  │                              │  │ │
│  │ ┌────────────────┐ │  │  ┌──────────────────────┐  │  │ │
│  │ │ Python 异步    │ │  │  │ AI 消息              │  │  │ │
│  │ │ 1周前          │ │  │  │ bg:#ffffff,           │  │  │ │
│  │ └────────────────┘ │  │  │ border:1px rgba(...)  │  │  │ │
│  │                    │  │  │ r:8px, left-aligned   │  │  │ │
│  └────────────────────┘  │  │                        │  │  │ │
│                          │  │ 根据你的笔记，建议...   │  │  │ │
│                          │  │                        │  │  │ │
│                          │  │ 引用: ┌─────────────┐ │  │  │ │
│                          │  │       │PG连接池笔记  │ │  │  │ │
│                          │  │       └─────────────┘ │  │  │ │
│                          │  └──────────────────────┘  │  │ │
│                          │                              │  │ │
│                          │  ┌────────────────────────┐ │  │ │
│                          │  │ 输入你的问题...    [→] │ │  │ │
│                          │  │ bg:#f6f5f4, r:12px    │ │  │ │
│                          │  └────────────────────────┘ │  │ │
│                          └──────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

**设计规格**：
- 对话列表: `w:260px`, 项 `h:48px 16px/500 Inter`, 激活态同 sidebar
- 用户消息气泡: `bg:#f6f5f4`, `r:8px`, `p:12px 16px`, 右对齐, max-width `70%`
- AI 消息气泡: `bg:#ffffff`, `border:1px rgba(0,0,0,0.08)`, `r:8px`, `p:12px 16px`, 左对齐
- 引用标注: `pill badge` 样式链接到源笔记, 点击跳转 `NoteEditorView`
- 流式输出: 琥珀色脉冲点 `●` 动画指示生成中
- 输入框: `bg:#f6f5f4`, `r:12px`, `p:10px 16px`, border `1px solid rgba(0,0,0,0.1)`, focus `#e5a024`
- 发送按钮: ghost `→` 图标, 无文字

### 5.6 知识图谱

```
┌─────────────────────────────────────────────────────────┐
│  🕸️ 知识图谱                      [📌 聚焦] [⚪ ○ ○]   │
│  full-width canvas, bg:#ffffff                          │
│                                                         │
│              ●(PostgreSQL)                              │
│             /|\                                         │
│            / | \                                        │
│     ●(索引) ●(连接池) ●(复制)                           │
│           |     |     |                                 │
│           ●(Redis) ●(PgBouncer) ●(WAL)                 │
│           / \        |                                  │
│          /   \       |                                  │
│   ●(缓存)  ●(消息队列) ●(性能调优)                      │
│                                                         │
│ Legend: ● 当前活跃  ○ 已归档  ─ 直接链接  - - 推荐关联  │
└─────────────────────────────────────────────────────────┘
```

**设计规格**：
- 画布: `bg:#ffffff`, 全屏, 支持缩放平移
- 节点默认: 圆点 `r:8px`, `fill:#615d59`
- 节点悬停: `r:12px`, `fill:#e5a024`, `shadow:rgba(229,160,36,0.3) 0px 0px 8px`
- 节点选中: `fill:#e5a024`, `border:2px #d4941a`, 显示笔记标题标签
- 连线: `1px solid rgba(0,0,0,0.08)`, 推荐连线用虚线 `#e5a024`
- 控制栏: 左上浮动, ghost按钮组, `r:6px`
- 图例: 右下固定, `12px/400 Inter`, color `#a39e98`

### 5.7 路由设计

```
/                         → redirect → /notes
/notes                    → NoteListView
/notes/:id                → NoteEditorView
/daily                    → DailyNoteView (今天)
/daily/:date              → DailyNoteView (指定日期)
/discovery                → DiscoveryWall          # «ureka» 核心
/graph                    → GraphView
/chat                     → ChatView
/chat/:sessionId          → ChatView (指定对话)
/imports                  → ImportManager
/tags                     → TagManager
/categories               → CategoryManager
/settings                 → SettingsView
/auth/login               → LoginView
/auth/register            → RegisterView
```

### 5.8 基础组件规格

复用的基础组件统一规范：

| 组件 | 规格 |
|---|---|
| **Primary 按钮** | `bg:#e5a024`, 白字, `r:6px`, `p:8px 20px`, hover `#d4941a`, active `scale(0.97)` |
| **Secondary 按钮** | `bg:rgba(0,0,0,0.05)`, `r:6px`, `p:8px 16px`, hover `rgba(0,0,0,0.08)` |
| **Ghost 按钮** | 透明底, hover `rgba(0,0,0,0.05)`, `r:6px`, `p:6px 8px` (工具栏/图标) |
| **标签 Pill** | `r:9999px`, `p:2px 8px`, `12px/600`, letter-spacing `0.125px`, `bg:#fef8ee`, `text:#c4881b` |
| **AI 标签 Pill** | 同上但 `bg:#f8f0ff`, `text:#7c3aed` |
| **输入框** | `bg:#ffffff`, `border:1px rgba(0,0,0,0.15)`, `r:6px`, `p:8px 12px`, focus `border:#e5a024 + ring 3px rgba(229,160,36,0.15)`, placeholder `#a39e98` |
| **搜索框** | 同上 + 左侧 🔍 图标, `bg:#f6f5f4`, `r:6px` |
| **卡片** | `bg:#ffffff`, `border:1px rgba(0,0,0,0.08)`, `r:10px`, `shadow:4层卡片阴影` |
| **模态框** | `bg:#ffffff`, `r:12px`, `shadow:5层深阴影`, 半透明遮罩 `rgba(0,0,0,0.3)` |
| **下拉菜单** | `bg:#ffffff`, `r:8px`, `border:1px rgba(0,0,0,0.1)`, `shadow:4层`, `p:4px 0`, 项 `h:32px 14px/500` |
| **分页** | 数字按钮 `w:32px h:32px`, `r:6px`, 当前页 `bg:#e5a024` 白字 |

### 5.9 状态管理（Pinia Stores）

```
stores/
├── auth.ts               # 用户登录状态、token 管理
├── notes.ts              # 笔记列表、当前笔记、缓存
├── tags.ts               # 标签列表
├── categories.ts         # 分类树
├── search.ts             # 搜索状态、历史
├── discovery.ts          # 发现页数据
├── chat.ts               # 对话状态、WebSocket 连接
├── ui.ts                 # 侧边栏折叠、主题、全局加载
└── editor.ts             # 编辑器状态、自动保存
```

---

## 六、AI 与 ureka 发现引擎设计

### 6.1 发现引擎核心算法

这是 ureka 区别于普通知识库的灵魂模块。核心思路是**多信号融合推荐**：

```
┌─────────────────────────────────────────────┐
│              ureka Discovery Engine          │
│                                              │
│  信号输入:                                    │
│  ┌──────────┐ ┌──────────┐ ┌──────────────┐ │
│  │ 向量相似度│ │ 标签共现 │ │ 链接拓扑距离 │ │
│  │ (cosine) │ │ (Jaccard)│ │ (graph bfs)  │ │
│  └────┬─────┘ └────┬─────┘ └──────┬───────┘ │
│       │            │              │          │
│       └────────────┼──────────────┘          │
│                    ▼                          │
│            ┌─────────────┐                    │
│            │  加权融合    │                    │
│            │   + 时间衰减 │                    │
│            └──────┬──────┘                    │
│                   ▼                           │
│            ┌─────────────┐                    │
│            │  排序 + 去重 │                    │
│            └──────┬──────┘                    │
│                   ▼                           │
│  输出:  ┌─────────────────┐                   │
│         │ rediscover      │ 今日重发现         │
│         │ resonate        │ 灵感共振           │
│         │ serendipity     │ 随机邂逅           │
│         │ weekly_digest   │ 周灵感摘要         │
│         └─────────────────┘                   │
└─────────────────────────────────────────────┘
```

**时间衰减函数**：

```
decay_score = base_score × e^(-λ × days_since_last_view)

其中 λ 可调（默认 0.05，约 20 天半衰期）
这样既保证旧笔记不会彻底消失，又让最近活跃的笔记权重更高。
```

**四种发现模式**：

| 模式 | 触发方式 | 算法逻辑 |
|---|---|---|
| **今日重发现** | 每天自动 / 手动触发 | 选取 3-5 篇：时间衰减 × 标签相关性 × 历史浏览次数，混合加权排序 |
| **灵感共振** | 编辑笔记时侧边栏展示 | 当前笔记 embedding 与全库取 top-K 余弦相似度，过滤掉 3 个月内编辑过的 |
| **随机邂逅** | 手动「来一页」按钮 | 加权随机采样：久未访问的笔记有更大概被选中，类似「遗忘曲线」反函数 |
| **周期灵感摘要** | 每周定时任务 | 对本周创建/编辑的笔记聚类 → 每个 cluster 生成 AI 摘要 + 关联旧笔记 |

### 6.2 AI Pipeline 设计

```
                  ┌──────────────────────┐
  笔记创建/更新 ──▶│  Embedding Pipeline   │
                  │  ┌────────────────┐  │
                  │  │ 1. 文本分块   │  │
                  │  │ 2. 向量生成   │  │
                  │  │ 3. 存入pgvector│  │
                  │  └────────────────┘  │
                  └──────────────────────┘

                  ┌──────────────────────┐
  定时任务 / 触发 ─▶│  Summarization       │
                  │  ┌────────────────┐  │
                  │  │ 每日摘要      │  │
                  │  │ 灵感卡片      │  │
                  │  │ 自动标签建议  │  │
                  │  └────────────────┘  │
                  └──────────────────────┘

  用户提问 ────────▶│  RAG Pipeline         │
                  │  ┌────────────────┐  │
                  │  │ 1. query编码   │  │
                  │  │ 2. 向量检索Top-K│  │
                  │  │ 3. 上下文拼接  │  │
                  │  │ 4. LLM生成回答 │  │
                  │  │ 5. 引用标注    │  │
                  │  └────────────────┘  │
                  └──────────────────────┘
```

### 6.3 AI 模型配置（可切换）

```
# .env 或用户偏好配置
AI_PROVIDER=openai        # openai | ollama | custom
AI_API_KEY=sk-xxx
AI_BASE_URL=https://api.openai.com/v1  # 兼容 Ollama: http://localhost:11434/v1

EMBEDDING_MODEL=text-embedding-3-small   # OpenAI
# 或 nomic-embed-text (Ollama)
EMBEDDING_DIMENSION=1536

CHAT_MODEL=gpt-4o-mini    # 对话模型
# 或 llama3.1 (Ollama)

CHUNK_SIZE=500            # 文本分块大小
CHUNK_OVERLAP=100         # 分块重叠
TOP_K_RETRIEVAL=5         # RAG 检索数量
```

---

## 七、CLI 设计

### 7.1 命令清单

```bash
ureka setup                        # 交互式配置 Server 地址 + API Key
ureka                              # 交互式主菜单（TUI）
ureka new [title]                  # 创建笔记，可选 --tags, --category
ureka edit [id|title]              # 快速编辑（打开 $EDITOR）
ureka search <query>               # 全文搜索，--type=hybrid/semantic
ureka daily                        # 打开/创建今日每日笔记
ureka tags                         # 列出所有标签
ureka tags add <name>              # 创建标签
ureka import <url>                 # 导入 URL，--type=webpage/rss
ureka discover                     # 随机邂逅一篇旧笔记
ureka rediscover                   # 今日发现榜单
ureka ask "<question>"             # 向知识库提问
ureka serve                        # 启动 Web 服务（开发/生产）
ureka stats                        # 知识库统计（笔记数、字数、标签云）
ureka export                       # 导出（Markdown 打包 / JSON）
```

### 7.2 CLI 认证方式

CLI 使用 API Key 认证，不在 CLI 中做用户名密码登录。

```
首次配置：
  Web UI（Settings → API Keys）生成 Key → 复制 → ureka setup 粘贴

~/.ureka/config:
  server.url = http://localhost:8000
  api.key = uk_Ab3xK9m...xxxx

Server 未启动时：
  $ ureka new "xxx"
  ✗ Server not reachable at http://localhost:8000
  Run `ureka serve` to start the server.
```

### 7.3 CLI 到 API 的通信

```
CLI (click) ──HTTP──▶ FastAPI Server
              ──│──▶ Authorization: Bearer <api_key>
                └──▶ 若 serve 未运行，提示用户启动
```

---

## 八、目录结构（Monorepo）

```
ureka/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI 应用入口
│   │   ├── config.py                  # 配置管理（pydantic-settings）
│   │   ├── database.py                # DB 连接 + session
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── deps.py                # 依赖注入（get_db, get_current_user）
│   │   │   ├── v1/
│   │   │   │   ├── auth.py
│   │   │   │   ├── notes.py
│   │   │   │   ├── search.py
│   │   │   │   ├── tags.py
│   │   │   │   ├── categories.py
│   │   │   │   ├── attachments.py
│   │   │   │   ├── daily.py
│   │   │   │   ├── discovery.py
│   │   │   │   ├── imports.py
│   │   │   │   ├── chat.py
│   │   │   │   ├── links.py
│   │   │   ├── users.py
│   │   │   │   └── api_keys.py
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── note.py
│   │   │   ├── tag.py
│   │   │   ├── category.py
│   │   │   ├── attachment.py
│   │   │   ├── daily_note.py
│   │   │   ├── note_link.py
│   │   │   ├── note_embedding.py
│   │   │   ├── chat.py
│   │   │   ├── import_record.py
│   │   │   └── api_key.py
│   │   ├── schemas/
│   │   │   ├── user.py
│   │   │   ├── note.py
│   │   │   ├── search.py
│   │   │   └── common.py              # 分页、通用响应
│   │   ├── services/
│   │   │   ├── auth_service.py
│   │   │   ├── note_service.py
│   │   │   ├── search_service.py
│   │   │   ├── tag_service.py
│   │   │   ├── ai_service.py          # embedding + chat + summarizer
│   │   │   ├── discovery_service.py   # ureka 发现引擎
│   │   │   ├── import_service.py
│   │   │   ├── file_storage.py        # Markdown 文件 + 附件读写
│   │   │   └── embedding_pipeline.py  # 异步 embedding 生成
│   │   └── cli/
│   │       ├── __init__.py
│   │       ├── main.py                # click 入口
│   │       ├── commands/
│   │       │   ├── note.py
│   │       │   ├── search.py
│   │       │   ├── daily.py
│   │       │   ├── import_cmd.py
│   │       │   ├── discover.py
│   │       │   ├── ask.py
│   │       │   ├── serve.py
│   │       │   └── config_cmd.py
│   │       └── utils.py               # API client, output formatting
│   ├── alembic/
│   │   ├── versions/
│   │   └── env.py
│   ├── tests/
│   ├── requirements.txt
│   ├── pyproject.toml
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── main.ts
│   │   ├── App.vue
│   │   ├── router/
│   │   ├── stores/
│   │   ├── api/
│   │   ├── views/
│   │   ├── components/
│   │   │   ├── common/          # 通用组件
│   │   │   ├── editor/          # 编辑器相关
│   │   │   ├── note/            # 笔记相关
│   │   │   ├── discovery/       # 发现页组件
│   │   │   ├── graph/           # 图谱组件
│   │   │   ├── chat/            # 对话组件
│   │   │   └── layout/          # 布局组件
│   │   ├── composables/         # 组合式函数
│   │   ├── utils/
│   │   ├── types/               # TS 类型定义
│   │   └── assets/
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

## 九、部署方案

### 开发环境

```yaml
# docker-compose.yml (开发)
services:
  postgres:
    image: pgvector/pgvector:pg16
    ports: ["5432:5432"]
    environment:
      POSTGRES_DB: ureka
      POSTGRES_USER: ureka
      POSTGRES_PASSWORD: ureka_dev
    volumes:
      - pgdata:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]

  backend:
    build: ./backend
    ports: ["8000:8000"]
    volumes:
      - ./backend:/app
      - ./data:/data          # Markdown 文件 + 附件
    env_file: .env
    command: uvicorn app.main:app --reload --host 0.0.0.0

  frontend:
    build: ./frontend
    ports: ["5173:5173"]
    volumes:
      - ./frontend:/app
    command: npm run dev

volumes:
  pgdata:
```

### 生产部署

- 单机：Docker Compose + Caddy/Nginx 反向代理
- 前端 `npm run build` 静态文件由 Nginx 或 FastAPI 直接 serve
- 定期备份：PostgreSQL dump + Markdown 文件目录 tar
- 可选：MinIO 替代本地附件存储，便于扩展

---

## 十、MVP 范围建议

基于优先级，建议第一版交付以下功能：

1. 用户注册/登录
2. 笔记 CRUD（Markdown 文件 + DB 索引）
3. 标签管理
4. PostgreSQL 全文搜索
5. 附件上传下载
6. 每日笔记
7. CLI 基础命令（new/search/daily/serve）
8. Web 基础 UI（笔记列表 + 编辑器 + 搜索）

AI 和发现引擎在 Phase 2/3 逐步上线。
