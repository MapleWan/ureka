# ureka — 需求规格说明书 (SRS)

> 版本：v1.0 | 日期：2026-05-30 | 基于 design.md v0.1 及 prototype 原型整理

---

## 目录

1. [引言](#一引言)
2. [产品概述](#二产品概述)
3. [用户画像与用户故事](#三用户画像与用户故事)
4. [功能性需求](#四功能性需求)
5. [非功能性需求](#五非功能性需求)
6. [UI/UX 设计需求](#六uiux-设计需求)
7. [API 需求](#七api-需求)
8. [数据库需求](#八数据库需求)
9. [AI 与发现引擎需求](#九ai-与发现引擎需求)
10. [CLI 工具需求](#十cli-工具需求)
11. [验收标准](#十一验收标准)

---

## 一、引言

### 1.1 编写目的

本文档旨在为 **ureka** 项目提供完整、精确的需求规格说明，作为后续开发、测试、验收的依据。目标读者包括开发团队、UI 设计师、测试人员及项目管理人员。

### 1.2 项目背景

在当前的知识管理工具生态中，Notion 偏向被动存储，Obsidian 需要手动维护链接关系，缺少能够让沉淀知识「主动浮现」的机制。ureka 旨在填补这一空白——以 Markdown 为基石、AI 为引擎，构建一个「发现式」个人知识库系统。

### 1.3 术语定义

| 术语 | 说明 |
|------|------|
| 发现引擎 | ureka 的核心推荐算法模块，融合向量相似度、标签共现、链接拓扑和时间衰减信号 |
| 灵感共振 | 根据当前正在编辑的笔记内容，自动推荐历史相关笔记 |
| 今日重发现 | 每日自动推送的旧笔记推荐，基于时间衰减算法 |
| 随机邂逅 | 加权随机采样推荐，让被遗忘的笔记有机会重新出现 |
| RAG | Retrieval-Augmented Generation，检索增强生成 |
| Embedding | 文本向量化表示，用于语义相似度计算 |
| API Key | CLI/第三方集成的长期认证凭证，格式 `uk_<prefix><secret>` |

### 1.4 参考文档

- [DESIGN.md](../DESIGN.md) — 设计系统（Vercel Light + Linear Dark 双主题）
- [docs/design.md](./design.md) — 产品概要 & 技术设计文档 v0.1
- [docs/tasks.md](./tasks.md) — 任务拆分草稿
- [prototype/](../prototype/) — HTML/CSS/JS 交互原型

---

## 二、产品概述

### 2.1 产品愿景

**ureka** 是一个面向开发者和知识工作者的个人知识库系统。名字取自阿基米德的「Eureka!（我找到了！）」，核心理念不是「存储」，而是「发现与重发现」——让沉淀的知识在你需要时主动浮现，让相隔数月甚至数年的笔记产生意料之外的共鸣。

### 2.2 一句话描述

> 以 Markdown 为基石，以 AI 为引擎的发现式个人知识库。

### 2.3 产品定位

| 维度 | 描述 |
|------|------|
| 目标用户 | 开发者、技术写作者、研究人员、知识工作者 |
| 部署模式 | 自托管（Docker Compose 一键部署）+ 单机运行 |
| 核心差异 | AI 语义 + 时间衰减 + 随机邂逅的主动发现机制 |
| 存储格式 | Markdown 文件（可携带、可备份）+ 数据库索引 |
| 交互界面 | Web UI（Vue 3 SPA）+ CLI 工具（Python click） |

### 2.4 与传统笔记工具的核心差异

| 特性 | Notion | Obsidian | ureka |
|---|---|---|---|
| 存储格式 | 私有 | 本地 Markdown | Markdown 文件 + 数据库索引 |
| 发现机制 | 手动链接 | 双向链接 + 图谱 | AI 语义 + 时间衰减 + 随机邂逅 |
| 主动性 | 被动存储 | 被动关联 | **主动推荐、灵感共振、每日发现** |
| 搜索 | 关键词 | 关键词 | 关键词 + 向量语义混合搜索 |
| AI 深度 | 辅助写作 | 插件生态 | **原生 RAG、摘要、知识发现引擎** |

---

## 三、用户画像与用户故事

### 3.1 核心用户画像

| 画像 | 描述 | 典型场景 |
|------|------|---------|
| **开发者张三** | 日常需要记录技术笔记、代码片段、Bug 修复经验 | 快速记录、全文检索、代码高亮 |
| **研究员李四** | 需要关联大量文献笔记，发现跨领域关联 | AI 发现引擎、灵感共振、知识图谱 |
| **写作爱好者王五** | 每天写作，需要回顾历史素材获取灵感 | 每日发现、随机邂逅、标签管理 |

### 3.2 核心用户故事

**US-01** 作为用户，我能快速记录想法、技术笔记、代码片段，支持 Markdown 和代码高亮。

**US-02** 作为用户，我录入的每一条知识都能被全文检索到，毫秒级返回结果。

**US-03** 作为用户，系统能根据我正在编辑的内容，自动推荐相关的历史笔记（即使我没主动加标签）。

**US-04** 作为用户，每天打开系统时能看到「今日发现」——AI 自动关联和总结的灵感卡片。

**US-05** 作为用户，我能通过自然语言向知识库提问，得到基于我个人笔记的回答。

**US-06** 作为用户，我可以用浏览器书签、RSS 订阅等方式自动将外部信息导入知识库。

**US-07** 作为用户，我能在终端（CLI）中快速创建笔记、搜索、查看每日笔记。

**US-08** 作为用户，我能通过知识图谱可视化浏览笔记之间的关联关系。

**US-09** 作为用户，我能在明暗双主题之间切换，适应不同光线环境下的阅读体验。

**US-10** 作为用户，我可以在移动端（响应式）查看和编辑笔记。

---

## 四、功能性需求

### 4.1 用户认证与权限模块 (AUTH)

#### 4.1.1 Web 端认证

| ID | 需求 | 优先级 | 说明 |
|----|------|--------|------|
| AUTH-01 | 用户注册 | P0 | 用户名 + 邮箱 + 密码注册，密码 bcrypt 加密存储 |
| AUTH-02 | 用户登录 | P0 | 返回 JWT access_token（15min）+ refresh_token（7d, httpOnly cookie）|
| AUTH-03 | Token 自动刷新 | P0 | 前端自动检测 access_token 过期并静默刷新 |
| AUTH-04 | 用户登出 | P0 | 双 token 加入 Redis 黑名单，彻底失效 |
| AUTH-05 | 用户个人信息管理 | P1 | 查看/修改头像、邮箱、密码 |
| AUTH-06 | 用户偏好设置 | P1 | 默认 AI 模型、语言（zh-CN/en-US）、主题（light/dark/auto）、每日发现开关 |

#### 4.1.2 API Key 管理（CLI/第三方认证）

| ID | 需求 | 优先级 | 说明 |
|----|------|--------|------|
| AUTH-07 | API Key 生成 | P0 | 格式 `uk_<8位prefix><64位secret>`，创建时仅返回一次完整明文 |
| AUTH-08 | API Key 列表 | P1 | 显示 Key 前缀、名称、创建时间、最后使用时间、过期时间 |
| AUTH-09 | API Key 吊销 | P1 | 即时失效，is_active = false |
| AUTH-10 | API Key 过期 | P2 | 可选设置过期时间，到期自动失效 |
| AUTH-11 | 统一认证中间件 | P0 | Server 端优先匹配 API Key，再 fallback JWT |

### 4.2 笔记管理模块 (NOTES)

| ID | 需求 | 优先级 | 说明 |
|----|------|--------|------|
| NOTE-01 | 创建笔记 | P0 | POST /api/v1/notes，生成 Markdown 文件 + 写入数据库 |
| NOTE-02 | 编辑笔记 | P0 | PUT /api/v1/notes/{id}，更新文件 + 触发 embedding 异步重新生成 |
| NOTE-03 | 查看笔记详情 | P0 | GET /api/v1/notes/{id}，返回含标签、链接、分类信息 |
| NOTE-04 | 删除笔记 | P0 | 软删除到回收站，30 天后自动清理 |
| NOTE-05 | 笔记列表 | P0 | 分页、排序（更新时间/创建时间/标题）、过滤（全部/置顶/归档/分类/标签）|
| NOTE-06 | 置顶笔记 | P1 | 标记重要笔记，置顶显示在列表顶部 |
| NOTE-07 | 归档笔记 | P1 | 归档不活跃笔记，从默认列表中隐藏 |
| NOTE-08 | 笔记批量操作 | P2 | 批量删除、批量添加标签、批量移动到分类 |
| NOTE-09 | 笔记回收站 | P2 | 查看已删除笔记，支持恢复或永久删除 |
| NOTE-10 | 笔记内容自动保存 | P1 | 编辑器输入时自动保存到 localStorage 草稿，防止丢失 |
| NOTE-11 | 笔记字数统计 | P1 | 自动计算 word_count 和阅读时间 |
| NOTE-12 | 笔记摘要自动生成 | P2 | 从 Markdown 内容前 200 字自动提取 excerpt |

### 4.3 Markdown 编辑器模块 (EDITOR)

| ID | 需求 | 优先级 | 说明 |
|----|------|--------|------|
| EDIT-01 | WYSIWYG/Markdown 双模式编辑 | P0 | 基于 Tiptap 或 Milkdown，所见即所得 + 源码切换 |
| EDIT-02 | 工具栏 | P0 | 粗体、斜体、标题、代码块、链接、图片、引用、列表 |
| EDIT-03 | 代码高亮 | P0 | 多语言语法高亮（JetBrains Mono 等宽字体） |
| EDIT-04 | Wiki Link 双向链接 | P1 | `[[笔记标题]]` 语法自动创建笔记间链接 |
| EDIT-05 | 图片拖拽/粘贴上传 | P1 | 拖拽或 Ctrl+V 粘贴图片自动上传为附件 |
| EDIT-06 | Markdown 实时预览 | P1 | 分屏预览或切换预览模式 |
| EDIT-07 | 标题输入 | P0 | 无边框大字体标题区域，placehoㄒder 样式一致 |

### 4.4 标签管理模块 (TAGS)

| ID | 需求 | 优先级 | 说明 |
|----|------|--------|------|
| TAG-01 | 创建标签 | P0 | 名称 + 颜色（hex）+ 描述，每个用户标签独立 |
| TAG-02 | 编辑标签 | P1 | 修改名称、颜色、描述 |
| TAG-03 | 删除标签 | P0 | 解除所有笔记关联后删除 |
| TAG-04 | 按标签过滤笔记 | P0 | 列表页按标签筛选，标签云组件可视化 |
| TAG-05 | AI 自动标签建议 | P2 | 根据笔记内容自动推荐标签（AI 标签为紫色变体） |
| TAG-06 | 标签管理页面 | P1 | TagManager 视图，展示所有标签及关联笔记数 |

### 4.5 分类管理模块 (CATEGORIES)

| ID | 需求 | 优先级 | 说明 |
|----|------|--------|------|
| CAT-01 | 层级分类 | P1 | 支持无限层级嵌套（parent_id 自引用） |
| CAT-02 | 分类 CRUD | P1 | 创建、编辑、删除分类，拖拽排序 |
| CAT-03 | 按分类浏览笔记 | P1 | 分类目录树导航，按分类过滤笔记列表 |
| CAT-04 | 分类管理页面 | P1 | CategoryManager 视图 |

### 4.6 搜索模块 (SEARCH)

| ID | 需求 | 优先级 | 说明 |
|----|------|--------|------|
| SEARCH-01 | 全文搜索 | P0 | PostgreSQL tsvector + GIN 索引，支持中文分词（zhparser/jieba） |
| SEARCH-02 | 语义搜索 | P2 | pgvector 余弦相似度检索，自然语言查询 |
| SEARCH-03 | 混合搜索 | P2 | 全文 + 语义结果融合排序 |
| SEARCH-04 | 全局搜索栏 | P0 | Ctrl+K 唤起搜索弹层，sidebar 内嵌搜索框 |
| SEARCH-05 | 搜索结果高亮 | P1 | 搜索结果中关键词高亮显示 |
| SEARCH-06 | 搜索历史 | P2 | 记录最近搜索词，支持快捷复用 |
| SEARCH-07 | 搜索过滤 | P1 | 按标签、分类、时间范围过滤搜索结果 |

### 4.7 每日笔记模块 (DAILY)

| ID | 需求 | 优先级 | 说明 |
|----|------|--------|------|
| DAILY-01 | 按日期创建/查看 | P1 | GET/POST /api/v1/daily?date=YYYY-MM-DD，每天唯一一条 |
| DAILY-02 | 日期导航 | P1 | 日历组件或前后翻页，快速切换到任意日期 |
| DAILY-03 | AI 每日摘要 | P2 | AI 自动生成当日笔记摘要 |
| DAILY-04 | 心情标记 | P2 | 可选的心情 emoji 标记（mood 字段） |
| DAILY-05 | 每日笔记列表 | P1 | 按月份展示已写每日笔记的日期 |

### 4.8 附件管理模块 (ATTACHMENTS)

| ID | 需求 | 优先级 | 说明 |
|----|------|--------|------|
| ATT-01 | 附件上传 | P1 | 支持图片、PDF、文件，存储到 /data/attachments/ |
| ATT-02 | 附件下载 | P1 | 直接返回文件流 |
| ATT-03 | 附件删除 | P1 | 删除存储文件 + 数据库记录 |
| ATT-04 | 附件关联笔记 | P1 | 上传时可关联到某条笔记或独立存储 |
| ATT-05 | 文件去重 | P2 | MD5 hash 检测重复文件，避免冗余存储 |
| ATT-06 | 附件类型限制 | P1 | 可配置允许的文件类型和大小上限 |

### 4.9 发现引擎模块 (DISCOVERY) — ureka 核心

| ID | 需求 | 优先级 | 说明 |
|----|------|--------|------|
| DISC-01 | 今日重发现 | P2 | 每日自动推送 3-5 篇旧笔记，基于时间衰减 × 标签相关性 × 历史浏览量 |
| DISC-02 | 灵感共振 | P2 | 编辑笔记时侧边栏展示 Top-K 语义相似笔记，过滤 3 个月内编辑过的 |
| DISC-03 | 随机邂逅 | P2 | 加权随机采样，久未访问笔记更高概率被选中，支持「再来一页」重新随机 |
| DISC-04 | 周期灵感摘要 | P3 | 每周对本周新笔记聚类 → AI 生成摘要 + 关联旧笔记 |
| DISC-05 | 时间衰减算法 | P2 | decay_score = base_score × e^(-λ × days_since_last_view)，λ 默认 0.05 |
| DISC-06 | 多信号融合推荐 | P2 | 向量相似度(cosine) + 标签共现(Jaccard) + 链接拓扑(bfs) 加权融合 |

### 4.10 AI 对话模块 (CHAT)

| ID | 需求 | 优先级 | 说明 |
|----|------|--------|------|
| CHAT-01 | 创建对话会话 | P2 | POST /api/v1/chat/sessions，AI 自动命名标题 |
| CHAT-02 | 流式对话 | P2 | WebSocket /api/v1/chat/sessions/{id}/stream，逐 token 输出 |
| CHAT-03 | 历史消息 | P2 | GET 获取历史消息，支持滚动加载 |
| CHAT-04 | RAG 检索增强 | P2 | 用户提问 → query 编码 → pgvector 检索 Top-K → 拼接上下文 → LLM 生成 |
| CHAT-05 | 引用笔记标注 | P2 | AI 回答中引用笔记以 pill badge 展示，点击可跳转到源笔记 |
| CHAT-06 | 多对话管理 | P2 | 对话列表、删除对话、切换会话 |

### 4.11 知识图谱模块 (GRAPH)

| ID | 需求 | 优先级 | 说明 |
|----|------|--------|------|
| GRAPH-01 | 笔记关联图谱 | P2 | 基于 D3.js/vis-network 绘制节点连线图，节点为笔记，连线为链接关系 |
| GRAPH-02 | 图谱交互 | P2 | 缩放、平移、节点拖拽、悬停放大、点击跳转笔记 |
| GRAPH-03 | 推荐关联展示 | P2 | 虚线展示 AI 推荐的潜在关联（区分于直接链接） |
| GRAPH-04 | 图例说明 | P2 | 活跃/归档状态、直接链接/推荐关联的视觉区分 |

### 4.12 导入管理模块 (IMPORTS)

| ID | 需求 | 优先级 | 说明 |
|----|------|--------|------|
| IMP-01 | 网页内容导入 | P2 | POST /api/v1/imports/webpage，输入 URL 自动提取正文转为笔记 |
| IMP-02 | RSS 订阅导入 | P3 | 添加 RSS 源，定时抓取新文章自动创建笔记 |
| IMP-03 | 浏览器书签导入 | P3 | 导入书签 HTML 文件 |
| IMP-04 | 导入状态追踪 | P2 | pending → processing → success/failed |
| IMP-05 | 导入管理页面 | P2 | 查看导入记录、重试失败任务 |

### 4.13 CLI 工具模块 (CLI)

| ID | 需求 | 优先级 | 说明 |
|----|------|--------|------|
| CLI-01 | 初始化配置 | P0 | `ureka setup` 交互式配置 Server 地址 + API Key |
| CLI-02 | 创建笔记 | P0 | `ureka new [title]`，支持 --tags、--category |
| CLI-03 | 搜索笔记 | P0 | `ureka search <query>`，支持 --type=hybrid/semantic |
| CLI-04 | 每日笔记 | P1 | `ureka daily` 打开/创建今日笔记 |
| CLI-05 | 导入 URL | P2 | `ureka import <url>` --type=webpage/rss |
| CLI-06 | 知识库问答 | P2 | `ureka ask "<question>"` |
| CLI-07 | 启动服务 | P0 | `ureka serve` 启动 Web 服务 |
| CLI-08 | 随机邂逅 | P2 | `ureka discover` 随机邂逅一篇旧笔记 |
| CLI-09 | 今日发现 | P2 | `ureka rediscover` 查看今日发现榜单 |
| CLI-10 | 知识库统计 | P2 | `ureka stats` 笔记数、字数、标签云 |
| CLI-11 | 数据导出 | P2 | `ureka export` Markdown 打包 / JSON 导出 |
| CLI-12 | 交互式 TUI | P2 | `ureka`（无参数）进入交互式主菜单 |
| CLI-13 | 编辑笔记 | P1 | `ureka edit [id|title]` 打开 $EDITOR |

### 4.14 设置与系统模块 (SETTINGS)

| ID | 需求 | 优先级 | 说明 |
|----|------|--------|------|
| SET-01 | 主题切换 | P0 | Light（Vercel 黑白精准）/ Dark（Linear 近黑画布）双主题 |
| SET-02 | 主题持久化 | P0 | localStorage 保存主题选择，auto 模式跟随系统 |
| SET-03 | 响应式布局 | P1 | Mobile <640px, Tablet 640-1024px, Desktop 1024-1440px, Large >1440px |
| SET-04 | 侧边栏折叠 | P1 | 桌面端可折叠，移动端 overlay 模式 |
| SET-05 | AI 模型配置 | P2 | 切换 OpenAI / Ollama / 自定义 endpoint |
| SET-06 | 数据导出 | P2 | Markdown 打包下载 + JSON 导出 |
| SET-07 | 数据备份 | P2 | PostgreSQL dump + Markdown 文件目录 tar |
| SET-08 | API Key 管理页面 | P1 | Settings 中管理所有 API Key |

---

## 五、非功能性需求

### 5.1 性能需求

| ID | 需求 | 指标 |
|----|------|------|
| PERF-01 | API 响应时间 | 95% 请求 < 200ms（不含 AI 调用）|
| PERF-02 | 全文搜索响应 | < 100ms（1 万条笔记规模）|
| PERF-03 | 语义搜索响应 | < 500ms（含向量检索）|
| PERF-04 | 页面首次加载 | < 2s (LCP) |
| PERF-05 | 编辑器输入延迟 | < 50ms |
| PERF-06 | AI 流式首 Token | < 2s（WebSocket 连接建立到首个 token）|
| PERF-07 | 并发支持 | 单机支持 50 并发用户 |

### 5.2 可用性需求

| ID | 需求 | 说明 |
|----|------|------|
| UX-01 | 键盘快捷键 | Ctrl+K 全局搜索、Ctrl+N 新建笔记、Ctrl+S 保存、Ctrl+/ 快捷键帮助面板 |
| UX-02 | Toast 消息提示 | 操作成功/失败统一 Toast 通知，3 秒自动消失 |
| UX-03 | 加载状态 | 骨架屏 + 进度条展示加载过程 |
| UX-04 | 空状态引导 | 列表为空时展示引导提示和快捷操作入口 |
| UX-05 | 错误处理 | 友好的错误消息和重试建议，避免技术堆栈展示 |
| UX-06 | 自动保存 | 编辑器草稿自动保存到 localStorage，防止意外关闭丢失数据 |

### 5.3 安全性需求

| ID | 需求 | 说明 |
|----|------|------|
| SEC-01 | 密码加密 | bcrypt 哈希存储，不可逆 |
| SEC-02 | JWT 安全 | access_token 15min 过期，refresh_token httpOnly Cookie，登出后 Redis 黑名单 |
| SEC-03 | API Key 安全 | SHA-256(prefix + secret) 哈希存储，仅创建时返回一次明文 |
| SEC-04 | 输入校验 | 所有 API 输入做类型校验 + SQL 注入防护（ORM 参数化查询）|
| SEC-05 | CORS 配置 | 严格的跨域白名单配置 |
| SEC-06 | 速率限制 | API 级别限流（如 100 req/min per user）|
| SEC-07 | 文件上传安全 | 文件类型白名单 + 大小限制 + 病毒扫描（可选）|
| SEC-08 | 环境变量管理 | .env 文件不进入版本控制，SECRET_KEY 必须更换 |

### 5.4 可维护性需求

| ID | 需求 | 说明 |
|----|------|------|
| MAIN-01 | 代码结构 | Monorepo（backend/ + frontend/），模块化分层 |
| MAIN-02 | API 文档 | FastAPI 自动生成 OpenAPI/Swagger 文档 |
| MAIN-03 | 数据库迁移 | Alembic 管理所有 DDL 变更，支持版本回滚 |
| MAIN-04 | 日志系统 | 结构化日志（JSON 格式），支持分级（DEBUG/INFO/WARN/ERROR）|
| MAIN-05 | 健康检查 | /health 端点返回 DB、Redis 连接状态 |
| MAIN-06 | 测试覆盖 | 核心服务单元测试覆盖率 > 80%，关键 API 集成测试 |

### 5.5 可部署性需求

| ID | 需求 | 说明 |
|----|------|------|
| DEP-01 | Docker 化部署 | docker-compose.yml 一键启动 PostgreSQL + Redis + backend + frontend |
| DEP-02 | 环境配置 | .env.example 模板，清晰注释每个变量 |
| DEP-03 | 数据持久化 | PostgreSQL 数据卷 + Markdown 文件目录挂载 |
| DEP-04 | 反向代理支持 | 支持 Nginx/Caddy 反向代理，提供示例配置 |

### 5.6 兼容性需求

| ID | 需求 | 说明 |
|----|------|------|
| COMP-01 | 浏览器支持 | Chrome 90+, Firefox 90+, Safari 15+, Edge 90+ |
| COMP-02 | Python 版本 | Python 3.11+ |
| COMP-03 | Node.js 版本 | Node.js 20+ |
| COMP-04 | PostgreSQL 版本 | PostgreSQL 16 + pgvector 扩展 |
| COMP-05 | AI 提供商兼容 | OpenAI API / Ollama（本地）/ 自定义 OpenAI 兼容 endpoint |

---

## 六、UI/UX 设计需求

### 6.1 设计系统总览

ureka 采用双主题设计系统：

| 主题 | 灵感来源 | 特点 |
|------|---------|------|
| Light（Vercel 风格）| Vercel 设计语言 | 黑白精准，shadow-as-border 技木，Geist 风格压缩字间距 |
| Dark（Linear 风格）| Linear 设计语言 | 近黑画布，indigo 强调色，亮度堆叠式层级 |

### 6.2 布局需求

| 区域 | 规格 | 说明 |
|------|------|------|
| 页面头部 | h:56px, bg 跟随主题 | Logo + 全局搜索 + 新建按钮 + 用户头像 |
| 侧边栏 | w:260px, 可折叠 | 导航菜单 + 标签云 + 快捷操作 |
| 主内容区 | 弹性宽度, max-w:1200px | p:24px，路由匹配视图渲染 |
| 响应式断点 | 640/1024/1440px | Mobile/Tablet/Desktop/Large |

### 6.3 页面清单

| 路由 | 页面名称 | 原型文件 | 说明 |
|------|---------|---------|------|
| `/notes` | 笔记列表 | notes.js | 卡片网格 + 分页 + 过滤排序 |
| `/notes/:id` | 笔记编辑器 | editor.js | 含标题、工具栏、正文、右侧面板 |
| `/discovery` | 发现页 | discovery.js | 今日重发现 + 灵感瀑布流 + 随机邂逅 |
| `/graph` | 知识图谱 | graph.js | D3 力导向图，全屏 canvas |
| `/chat` | AI 对话 | chat.js | 双栏布局（对话列表 + 聊天区） |
| `/chat/:sessionId` | AI 对话（指定会话）| chat.js | 同上，加载指定会话 |
| `/daily` | 每日笔记 | daily.js | 按日期读写 |
| `/daily/:date` | 每日笔记（指定日期）| daily.js | 查看历史某日的笔记 |
| `/tags` | 标签管理 | other.js | 标签列表 + 编辑 |
| `/categories` | 分类管理 | other.js | 分类树 + 编辑 |
| `/imports` | 导入管理 | other.js | 导入记录列表 |
| `/settings` | 设置 | settings.js | 个人信息 + 偏好 + API Keys |
| `/auth/login` | 登录 | - | 登录表单 |
| `/auth/register` | 注册 | - | 注册表单 |

### 6.4 基础组件规格

参见 DESIGN.md 中的详细定义。核心组件：

- **Primary Button**: 主题 accent 色背景，白色文字，r:6px，hover 加深
- **Secondary Button**: 半透明背景，主题文字色，r:6px
- **Ghost Button**: 透明背景，hover 半透明背景（工具栏/图标）
- **Tag Pill**: r:9999px 全圆角，琥珀色（普通）/ 紫色（AI 标签）
- **Input**: 白色/半透明背景，1px 边框，focus 带 ring
- **Card**: 白色/深色表面背景，whisper-weight 边框，多层阴影
- **Modal**: 白色/深色表面背景，r:12px，半透明遮罩
- **Toast**: 右上角弹出，3 秒自动消失，支持 info/success/warning/error

---

## 七、API 需求

### 7.1 接口总览

| 模块 | 路径前缀 | 主要接口数 |
|------|---------|-----------|
| 认证 | `/api/v1/auth` | register, login, refresh, logout |
| 用户 | `/api/v1/users` | me, preferences, api-keys CRUD |
| 笔记 | `/api/v1/notes` | CRUD, 分页, 过滤, 排序 |
| 搜索 | `/api/v1/search` | 全文搜索, 语义搜索, 混合搜索 |
| 标签 | `/api/v1/tags` | CRUD, 按标签查笔记 |
| 分类 | `/api/v1/categories` | 层级 CRUD |
| 附件 | `/api/v1/attachments` | 上传, 下载, 删除, 关联 |
| 每日笔记 | `/api/v1/daily` | 按日期读写 |
| 发现 | `/api/v1/discovery` | rediscover, resonate, random |
| 导入 | `/api/v1/imports` | 网页/RSS/书签导入 |
| AI 对话 | `/api/v1/chat` | 会话管理 + WebSocket 流式 |
| 链接 | `/api/v1/links` | 笔记间链接关系 |

### 7.2 认证方案

两种认证方式并存：

- **Web 端**: JWT（access_token 15min + refresh_token 7d httpOnly cookie）
- **CLI/第三方**: API Key（`uk_<prefix><secret>`），长期有效，SHA-256 哈希存储

Server 中间件统一处理：优先匹配 API Key → fallback JWT。

### 7.3 通用规范

- 所有列表接口支持分页：`?page=1&page_size=20`
- 统一响应格式：`{ "code": 0, "message": "ok", "data": {...} }`
- 错误响应：`{ "code": 40001, "message": "error description", "data": null }`
- API 版本前缀：`/api/v1/`
- 详尽的 OpenAPI 文档（FastAPI 自动生成）

---

## 八、数据库需求

### 8.1 数据库选型

- **主数据库**: PostgreSQL 16 (+ pgvector 向量扩展)
- **缓存/会话**: Redis 7
- **文件存储**: 本地文件系统，`/data/notes/`（Markdown），`/data/attachments/`（附件）

### 8.2 核心数据表

| 表名 | 说明 | 核心字段数 |
|------|------|-----------|
| users | 用户账户 | 7 字段 |
| notes | 笔记元数据 | 11 字段 |
| tags | 标签（用户私有）| 5 字段 |
| note_tags | 笔记-标签多对多 | 2 字段 |
| categories | 层级分类 | 5 字段 |
| daily_notes | 每日笔记 | 6 字段 |
| attachments | 附件 | 7 字段 |
| note_links | 笔记间双向链接 | 5 字段 |
| note_embeddings | 向量嵌入（pgvector）| 6 字段 |
| chat_sessions | AI 对话会话 | 5 字段 |
| chat_messages | 对话消息 | 6 字段 |
| api_keys | API Key 管理 | 8 字段 |
| import_records | 导入记录 | 8 字段 |
| user_preferences | 用户偏好 | 5 字段 |

### 8.3 关键索引

| 索引 | 表 | 类型 | 用途 |
|------|-----|------|------|
| idx_notes_fts | notes | GIN | 全文搜索（tsvector on title+excerpt+content）|
| idx_notes_updated | notes | B-tree | 按更新时间排序 |
| idx_embeddings_cosine | note_embeddings | IVFFlat | 向量余弦相似度检索 |
| unique_user_date | daily_notes | UNIQUE | 每日笔记唯一 |

---

## 九、AI 与发现引擎需求

### 9.1 AI Pipeline

```
笔记创建/更新 → Embedding Pipeline（分块→向量化→pgvector存储）
定时任务      → Summarization（每日摘要/灵感卡片/自动标签）
用户提问      → RAG Pipeline（query编码→向量检索→上下文拼接→LLM生成）
```

### 9.2 发现引擎算法

**四种发现模式**：

1. **今日重发现** — 选取 3-5 篇旧笔记：时间衰减 × 标签相关性 × 历史浏览量混合加权
2. **灵感共振** — 当前笔记 embedding 与全库 top-K 余弦相似度，过滤最近 3 个月笔记
3. **随机邂逅** — 加权随机采样，遗忘曲线反函数（越久未访问越可能被选中）
4. **周期摘要** — 每周笔记聚类 → AI 生成摘要 + 关联旧笔记

**时间衰减函数**：`decay_score = base_score × e^(-0.05 × days_since_last_view)`（约 20 天半衰期）

### 9.3 AI 模型配置

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| AI_PROVIDER | openai | openai / ollama / custom |
| EMBEDDING_MODEL | text-embedding-3-small | 向量维度 1536 |
| CHAT_MODEL | gpt-4o-mini | 对话生成模型 |
| CHUNK_SIZE | 500 | 文本分块大小 |
| CHUNK_OVERLAP | 100 | 分块重叠字数 |
| TOP_K_RETRIEVAL | 5 | RAG 检索返回数量 |

---

## 十、CLI 工具需求

### 10.1 命令清单

| 命令 | 优先级 | 说明 |
|------|--------|------|
| `ureka setup` | P0 | 交互式配置 Server URL + API Key |
| `ureka serve` | P0 | 启动 Web 服务 |
| `ureka new [title]` | P0 | 创建笔记（--tags, --category） |
| `ureka search <query>` | P0 | 全文搜索（--type=hybrid/semantic） |
| `ureka daily` | P1 | 打开/创建今日每日笔记 |
| `ureka edit [id/title]` | P1 | 打开 $EDITOR 编辑笔记 |
| `ureka tags` | P1 | 列出标签 |
| `ureka tags add <name>` | P1 | 创建标签 |
| `ureka import <url>` | P2 | 导入 URL（--type=webpage/rss） |
| `ureka discover` | P2 | 随机邂逅一篇旧笔记 |
| `ureka rediscover` | P2 | 今日发现榜单 |
| `ureka ask "<question>"` | P2 | 向知识库提问 |
| `ureka stats` | P2 | 知识库统计 |
| `ureka export` | P2 | 数据导出 |
| `ureka` | P2 | 交互式 TUI 主菜单 |

### 10.2 CLI 技术选型

- 框架: Python click
- 终端美化: rich
- 认证: API Key (Authorization: Bearer uk_xxx)
- 配置存储: ~/.ureka/config

---

## 十一、验收标准

### 11.1 MVP（Phase 1-6）验收标准

| # | 验收条件 | 关联需求 |
|---|---------|---------|
| 1 | 用户可以注册、登录、登出，token 自动刷新 | AUTH-01 ~ AUTH-06 |
| 2 | 用户可以创建、编辑、查看、删除笔记 | NOTE-01 ~ NOTE-04 |
| 3 | 笔记支持 Markdown 编辑和代码语法高亮 | EDIT-01 ~ EDIT-03 |
| 4 | 笔记列表可按时间/标题排序，按标签过滤 | NOTE-05, TAG-04 |
| 5 | 列表搜索框可以全文搜索笔记内容 | SEARCH-01, SEARCH-04 |
| 6 | 用户可创建标签并关联到笔记 | TAG-01 ~ TAG-04 |
| 7 | 用户可上传附件并关联笔记 | ATT-01 ~ ATT-04 |
| 8 | 用户可创建和查看每日笔记 | DAILY-01, DAILY-02 |
| 9 | CLI 可完成 new/search/daily/serve 命令 | CLI-01 ~ CLI-04, CLI-07 |
| 10 | Web 界面支持明暗主题切换和响应式布局 | SET-01 ~ SET-03 |
| 11 | Docker Compose 一键启动完整开发环境 | DEP-01 |

### 11.2 AI 阶段（Phase 8）验收标准

| # | 验收条件 | 关联需求 |
|---|---------|---------|
| 1 | 笔记创建后自动生成 embedding 向量 | - |
| 2 | 语义搜索返回语义相关笔记（非仅关键词匹配）| SEARCH-02 |
| 3 | 发现页展示「今日重发现」推荐卡片 | DISC-01 |
| 4 | 编辑器侧边栏展示「灵感共振」推荐 | DISC-02 |
| 5 | 「随机邂逅」能展示被遗忘的旧笔记 | DISC-03 |
| 6 | AI 对话基于用户笔记回答问题 | CHAT-01 ~ CHAT-05 |
| 7 | 知识图谱可交互式浏览笔记关联 | GRAPH-01 ~ GRAPH-04 |

---

> **文档状态**: 待评审 | **下一步**: 基于本需求规格说明书制定《开发计划书》
