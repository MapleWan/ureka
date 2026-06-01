## 为什么（Why）

Phase 4（标签/分类）已完成，用户现在可以组织笔记。但随着笔记库增长，仅靠标签/分类浏览已不够用 —— 用户需要能通过搜索内容即时找到笔记。Phase 5 作为第五个里程碑（M5），交付全文搜索功能，让用户能够跨笔记标题、摘要和正文进行搜索，并支持中文。

## 变更内容（What Changes）

- **PostgreSQL 全文搜索引擎**：在 notes 表创建 tsvector 列（标题 + 摘要 + 正文），建立 GIN 索引实现快速检索，通过 jieba 集成实现中文分词
- **搜索 API 端点**：`GET /api/v1/search?q=&type=fulltext`，支持相关性加权排序（标题 > 摘要 > 正文）、高亮摘要和分页
- **全局搜索弹层（Ctrl+K）**：类似命令面板的搜索对话框，通过 Ctrl+K 唤起，支持即时输入搜索、键盘导航（↑↓ Enter Esc）和高亮匹配结果
- **侧边栏搜索集成**：侧边栏快捷搜索输入框，可跳转至完整搜索结果页
- **CLI 搜索命令**：`ureka search <query>`，在终端中进行搜索并格式化输出结果

## 能力（Capabilities）

### 新增能力

- `fulltext-search`：PostgreSQL 全文搜索引擎，包含 tsvector 生成、GIN 索引、jieba 中文分词、跨标题/摘要/正文的相关性加权排序
- `search-api`：REST API 端点 GET /api/v1/search，支持查询参数、类型过滤、分页结果和高亮摘要片段
- `frontend-search`：全局搜索弹层（Ctrl+K）、带关键词高亮的搜索结果页、侧边栏快捷搜索集成
- `cli-search`：CLI 搜索命令（`ureka search <query>`），终端格式化输出

### 修改的能力

无 —— 所有能力均为新增。现有的笔记、标签、分类 spec 不变。

## 影响范围（Impact）

- **后端**：新增 `search_service.py`、`endpoints/search.py`、`schemas/search.py`、tsvector/GIN 索引的 Alembic 迁移文件、jieba 依赖
- **前端**：新增 `components/search/GlobalSearchBar.vue`、搜索弹层 composable、`stores/search.ts`、侧边栏搜索输入框、`SearchResultView.vue`
- **CLI**：新增 `commands/search.py`，实现 `ureka search` 命令
- **依赖**：`jieba`（Python 中文分词库），前端无需新增依赖
