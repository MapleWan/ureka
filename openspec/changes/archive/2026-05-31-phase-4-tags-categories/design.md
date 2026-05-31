## Context

Phase 3 已完成笔记核心 CRUD（创建/读取/更新/软删除/置顶/归档），但笔记缺少组织和分类维度。当前 Note model 不含 category_id 外键，也没有标签系统。用户面对日益增长的笔记集合，迫切需要标签（多对多）和分类（树形层级）两种组织方式来高效管理知识库。

后端技术栈：FastAPI + SQLAlchemy 2.0 async + PostgreSQL + Alembic
前端技术栈：Vue 3 + TypeScript + Pinia + Naive UI
现有模式：Service 层封装业务逻辑，Endpoint 层处理 HTTP，Schema 层做 Pydantic 校验

## Goals / Non-Goals

**Goals:**
- 实现标签的完整 CRUD，支持用户隔离
- 实现分类的完整 CRUD，支持无限层级树形结构
- 笔记可与多个标签关联（多对多），可归属一个分类（多对一）
- 笔记列表可按标签过滤
- 编辑器内可添加/移除标签和选择分类
- NoteCard 卡片展示标签 pills
- 提供标签管理页和分类管理页

**Non-Goals:**
- 标签不实现层级/嵌套（标签是扁平结构）
- 分类不实现多对多（一个笔记仅归属一个分类）
- 不在本 Phase 实现标签颜色自定义调色板（使用预设颜色列表即可）
- 不实现分类拖拽排序的前端交互（后端 sort_order 字段预留，前端可在后续 Phase 实现）
- 不实现按分类过滤笔记列表的独立 UI（通过后续 Phase 优化）

## Decisions

### 1. 数据模型设计

**tags 表**：独立实体表，user_id 做用户隔离，color 存储 hex 颜色值
```sql
tags (id UUID PK, user_id UUID FK→users, name VARCHAR(100), color VARCHAR(7), description VARCHAR(500), created_at, updated_at)
UNIQUE(user_id, name) — 同一用户下标签名唯一
```

**note_tags 表**：多对多关联表，双外键 + 级联删除
```sql
note_tags (note_id UUID FK→notes ON DELETE CASCADE, tag_id UUID FK→tags ON DELETE CASCADE, created_at)
PRIMARY KEY(note_id, tag_id)
```
- 选择：使用独立关联表而非 JSONB 数组 → 理由：保证引用完整性，支持 JOIN 查询按标签过滤，可扩展关联元数据

**categories 表**：邻接表模型（parent_id 自引用），支持无限层级
```sql
categories (id UUID PK, user_id UUID FK→users, name VARCHAR(200), parent_id UUID FK→categories nullable, sort_order INT DEFAULT 0, created_at, updated_at)
UNIQUE(user_id, name, parent_id) — 同父级下分类名唯一
```
- 选择：邻接表模型（parent_id）而非物化路径或嵌套集 → 理由：实现简单，层级变更成本低（只需改 parent_id），树深度预期不超过 4-5 层，Python 递归构建树性能可接受。若未来性能瓶颈可引入 ltree 扩展或物化路径。

**notes 表扩展**：添加 category_id 外键
```sql
ALTER TABLE notes ADD COLUMN category_id UUID REFERENCES categories(id) ON DELETE SET NULL
```
- 选择：`ON DELETE SET NULL` 而非 `CASCADE` → 理由：删除分类不应删除笔记，仅解除关联

### 2. API 设计

**标签路由**：`/api/v1/tags`
- `POST /` — 创建标签（name, color, description）
- `GET /` — 标签列表（支持 ?sort=name|created_at|note_count）
- `GET /{id}` — 标签详情（含关联笔记数）
- `PUT /{id}` — 更新标签
- `DELETE /{id}` — 删除标签（级联删除 note_tags 关联）

**分类路由**：`/api/v1/categories`
- `POST /` — 创建分类（name, parent_id 可选）
- `GET /` — 获取分类树（递归构建嵌套结构）
- `GET /{id}` — 分类详情（含子分类列表）
- `PUT /{id}` — 更新分类（name, parent_id, sort_order）
- `DELETE /{id}` — 删除分类（有子分类时拒绝，需先删除子分类）

**笔记-标签关联路由**：挂在 `/api/v1/notes/{id}/tags`
- `POST /` — 关联标签（body: {tag_ids: [...]}）
- `DELETE /{tag_id}` — 取消关联

**笔记列表过滤扩展**：`GET /api/v1/notes?tag_id=xxx` — 返回包含指定标签的笔记

**笔记创建/更新扩展**：
- `POST /api/v1/notes` body 增加可选字段 `tag_ids: list[UUID]` 和 `category_id: UUID`
- `PUT /api/v1/notes/{id}` body 增加可选字段 `tag_ids: list[UUID]` 和 `category_id: UUID`
- `GET /api/v1/notes/{id}` 响应增加 `tags: list[TagResponse]` 和 `category: CategoryResponse | null`

### 3. 前端组件设计

**TagSelector**：基于 Naive UI 的 NSelect 组件实现多选标签，支持搜索过滤、创建新标签入口
- 复用模式：作为编辑器右侧面板的一部分
- 数据来源：tags store 的全局标签列表

**CategorySelector**：基于 Naive UI 的 NTreeSelect 组件实现树形分类单选
- 数据来源：categories store 的分类树

**TagManagerView**：标签管理页，表格/卡片列表展示标签，支持内联编辑和删除确认
**CategoryManagerView**：分类管理页，树形列表 + 添加/编辑/删除操作

### 4. Service 层模式

遵循现有 note_service.py 的模式：
- `tag_service.py`：create_tag, get_tag, list_tags, update_tag, delete_tag, get_tags_for_note, set_note_tags
- `category_service.py`：create_category, get_category, get_category_tree, update_category, delete_category, reorder_categories

所有 Service 函数接收 `db: AsyncSession` 和 `user_id: UUID` 参数。

### 5. 迁移策略

单次 Alembic 迁移包含：
1. 创建 tags 表
2. 创建 categories 表
3. 创建 note_tags 表
4. ALTER TABLE notes ADD COLUMN category_id

回滚：删除 column + 三张表。

## Risks / Trade-offs

- **[风险] 邻接表树查询性能**：递归构建分类树在层级过深或数据量大时可能慢 → 缓解：categories 表数据量预期小（每用户 < 100），递归在应用层用 Python 完成；若日后性能瓶颈可加 ltree 或缓存树结构
- **[风险] 删除标签的级联影响**：删除标签会级联删除所有 note_tags 关联，用户可能误删 → 缓解：前端做二次确认弹窗，后端返回被删除标签关联的笔记数
- **[权衡] 标签与分类的关系**：标签是扁平多对多，分类是树形多对一，两种组织方式互补但不互通 → 设计上保持独立，用户可根据场景选用
- **[权衡] category_id 放在 notes 表**：一对一关系简单但限制了「一笔记多分类」的场景 → 当前设计满足 90% 需求，若日后需要多分类可迁移为 note_categories 关联表
