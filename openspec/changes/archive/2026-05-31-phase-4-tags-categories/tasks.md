## 1. 数据库迁移

- [x] 1.1 创建 Alembic 迁移文件：tags 表 (id, user_id, name, color, description, created_at, updated_at, UNIQUE(user_id, name))
- [x] 1.2 创建 Alembic 迁移文件：categories 表 (id, user_id, name, parent_id 自引用 FK, sort_order, created_at, updated_at, UNIQUE(user_id, name, parent_id))
- [x] 1.3 创建 Alembic 迁移文件：note_tags 多对多关联表 (note_id FK→notes ON DELETE CASCADE, tag_id FK→tags ON DELETE CASCADE, created_at, PK(note_id, tag_id))
- [x] 1.4 创建 Alembic 迁移文件：ALTER TABLE notes ADD COLUMN category_id UUID REFERENCES categories(id) ON DELETE SET NULL

## 2. 后端数据模型

- [x] 2.1 创建 Tag SQLAlchemy Model（backend/app/models/tag.py）
- [x] 2.2 创建 NoteTag SQLAlchemy Model — 多对多关联表（backend/app/models/note_tag.py）
- [x] 2.3 创建 Category SQLAlchemy Model（backend/app/models/category.py）
- [x] 2.4 更新 Note Model — 添加 category_id 外键 + tags relationship + category relationship
- [x] 2.5 更新 backend/app/models/__init__.py — 导出 Tag, NoteTag, Category

## 3. 后端 Schema

- [x] 3.1 创建 TagCreate, TagUpdate, TagResponse Pydantic Schema（backend/app/schemas/tag.py）
- [x] 3.2 创建 CategoryCreate, CategoryUpdate, CategoryResponse, CategoryTreeResponse Pydantic Schema（backend/app/schemas/category.py）
- [x] 3.3 扩展 NoteCreate — 添加可选 tag_ids 和 category_id 字段
- [x] 3.4 扩展 NoteUpdate — 添加可选 tag_ids 和 category_id 字段
- [x] 3.5 扩展 NoteListItem — 添加 tags 列表和 category 字段
- [x] 3.6 扩展 NoteResponse — 添加 tags 列表和 category 字段

## 4. 标签后端 Service + API

- [x] 4.1 创建 TagService（backend/app/services/tag_service.py）— create_tag, get_tag, list_tags, update_tag, delete_tag, get_tags_for_note
- [x] 4.2 创建标签 CRUD 端点（backend/app/api/v1/endpoints/tags.py）— POST/GET/GET:id/PUT/DELETE
- [x] 4.3 创建笔记-标签关联端点 — POST /api/v1/notes/{id}/tags（批量关联）, DELETE /api/v1/notes/{id}/tags/{tag_id}（取消关联）

## 5. 分类后端 Service + API

- [x] 5.1 创建 CategoryService（backend/app/services/category_service.py）— create_category, get_category, get_category_tree, update_category, delete_category, reorder_categories
- [x] 5.2 实现分类树递归构建逻辑（get_category_tree 返回嵌套结构，子节点按 sort_order 排序）
- [x] 5.3 实现循环引用检测（更新 parent_id 时检查不能指向自身或子孙节点）
- [x] 5.4 创建分类 CRUD 端点（backend/app/api/v1/endpoints/categories.py）— POST/GET/GET:id/PUT/DELETE

## 6. 笔记 API 扩展

- [x] 6.1 扩展 NoteService — create_note 支持 tag_ids/category_id，update_note 支持 tag_ids/category_id，get_note 返回 tags/category
- [x] 6.2 扩展笔记列表查询 — 添加 tag_id 过滤参数，列表项包含 tags 和 category
- [x] 6.3 注册路由 — 在 backend/app/api/v1/router.py 中注册 tags 和 categories 路由

## 7. 前端 Stores

- [x] 7.1 创建 Tags Store（frontend/src/stores/tags.ts）— tags 列表、fetchTags、createTag、updateTag、deleteTag
- [x] 7.2 创建 Categories Store（frontend/src/stores/categories.ts）— categoryTree、fetchCategories、createCategory、updateCategory、deleteCategory
- [x] 7.3 扩展 Notes Store — 添加 tagId 过滤状态、setTagFilter 方法
- [x] 7.4 扩展 Editor Store — 添加 selectedTags、selectedCategoryId 状态，save 时携带 tag_ids 和 category_id

## 8. 前端通用组件

- [x] 8.1 创建 TagSelector 组件（frontend/src/components/common/TagSelector.vue）— 多选标签下拉，支持搜索过滤
- [x] 8.2 创建 CategorySelector 组件（frontend/src/components/common/CategorySelector.vue）— 树形分类单选选择器

## 9. 前端管理页面

- [x] 9.1 创建 TagManagerView 页面（frontend/src/views/TagManagerView.vue）— 标签列表 + 创建/编辑弹窗 + 删除确认
- [x] 9.2 创建 CategoryManagerView 页面（frontend/src/views/CategoryManagerView.vue）— 树形分类展示 + 添加/编辑/删除操作
- [x] 9.3 添加路由 — /tags → TagManagerView, /categories → CategoryManagerView

## 10. 前端集成

- [x] 10.1 更新 NoteCard 组件 — 展示标签 pills（最多 3 个，超出显示 "+N"）
- [x] 10.2 更新 NoteListView — 工具栏添加标签过滤下拉
- [x] 10.3 更新 NoteEditorView — 右侧面板集成 TagSelector 和 CategorySelector
- [x] 10.4 更新 Sidebar 导航 — 添加 Tags 和 Categories 导航项
