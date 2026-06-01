## 1. 数据库迁移 — tsvector 列与 GIN 索引

- [x] 1.1 通过 Alembic 迁移为 `notes` 表添加 `search_vector` tsvector 列
- [x] 1.2 在 `notes.search_vector` 上创建 GIN 索引 `idx_notes_search_vector`
- [x] 1.3 将 `jieba` 添加到后端依赖（requirements.txt / pyproject.toml）

## 2. 搜索服务

- [x] 2.1 创建 `backend/app/services/search_service.py`，包含 jieba 分词辅助函数
- [x] 2.2 实现 tsvector 生成：对标题（×3 权重）、摘要（×2 权重）、正文（×1 权重）进行 jieba 分词，使用 `to_tsvector('simple', ...)` 构建加权 tsvector
- [x] 2.3 实现 `search_notes(db, user_id, query, page, page_size)`，使用 `plainto_tsquery` + `ts_rank` 排序，过滤 `deleted_at IS NULL` 并做用户隔离
- [x] 2.4 将 tsvector 更新集成到 `note_service.py` 的笔记创建和更新流程中
- [x] 2.5 实现摘要高亮：提取首个匹配位置周围的片段，将匹配词用 `<mark>` 标签包裹

## 3. 搜索 API

- [x] 3.1 创建 `backend/app/schemas/search.py` — SearchRequest 参数、SearchResultItem、SearchResponse（含分页）
- [x] 3.2 创建 `backend/app/api/v1/endpoints/search.py` — `GET /api/v1/search?q=&page=&page_size=&type=fulltext`
- [x] 3.3 在 `backend/app/api/v1/router.py` 中注册搜索路由
- [x] 3.4 验证搜索遵循用户隔离（仅返回认证用户自己的笔记） — search_notes 使用 `Note.user_id == user_id` 过滤，设计上已隔离

## 4. 前端搜索 Store 与结果页

- [x] 4.1 创建 `frontend/src/stores/search.ts` Pinia store — query、results、loading、error、searchHistory（localStorage，最多 10 条）
- [x] 4.2 创建 `frontend/src/views/SearchResultView.vue` — 卡片网格布局，含高亮摘要、分页和空状态
- [x] 4.3 在 `frontend/src/router/index.ts` 中添加 `/search` 路由
- [x] 4.4 在前端 API 客户端中添加搜索 API 方法 — 使用已有 api.get 通用方法，无需额外封装

## 5. 全局搜索弹层（Ctrl+K）

- [x] 5.1 创建 `frontend/src/components/search/GlobalSearchBar.vue` — 模态弹层，含搜索输入框、自动聚焦、300ms 防抖 API 调用
- [x] 5.2 实现键盘导航：↑↓ 切换选择、Enter 打开笔记、Esc 关闭
- [x] 5.3 实现点击外部区域关闭行为
- [x] 5.4 在 App.vue 或 composable 中注册 Ctrl+K / Cmd+K 全局键盘快捷键
- [x] 5.5 搜索结果展示高亮标题/摘要、标签和更新日期
- [x] 5.6 添加加载骨架屏状态和空结果提示

## 6. 侧边栏搜索集成

- [x] 6.1 在侧边栏组件中添加搜索输入框，聚焦/点击时打开 GlobalSearchBar 弹层
- [x] 6.2 侧边栏搜索输入框按 Enter 键时跳转到 `/search?q=<query>`

## 7. CLI 搜索命令

- [x] 7.1 创建 `backend/app/cli/commands/search.py` — `ureka search <query>` 命令
- [x] 7.2 在 CLI 主入口注册搜索命令
- [x] 7.3 使用 rich 表格格式化搜索结果：加粗标题、截断摘要、标签 pill、字数、人性化日期
- [x] 7.4 优雅处理配置缺失和空结果情况

## 8. 验证与收尾

- [x] 8.1 运行 `alembic upgrade head`，验证 `search_vector` 列和 GIN 索引存在
- [x] 8.2 创建含中文内容的测试笔记，验证 jieba 分词生效且搜索可返回该笔记
- [x] 8.3 验证 `EXPLAIN ANALYZE` 显示搜索查询走 GIN 索引扫描
- [x] 8.4 验证 Ctrl+K 弹层在所有页面均可正常唤起（笔记列表、编辑器、标签管理、分类管理）
- [x] 8.5 验证 CLI `ureka search` 返回格式化结果
- [x] 8.6 验证搜索遵循用户隔离（用户 A 搜索时看不到用户 B 的笔记）
