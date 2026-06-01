# CLAUDE.md

## 项目概述

ureka — 发现式个人知识库，技术栈：FastAPI + Vue 3 + PostgreSQL + Redis。

## 语言约定

- **OpenSpec 产物文件**（proposal.md、design.md、specs/*.md、tasks.md）必须使用中文撰写。章节标题、需求描述、场景说明均使用中文；技术标识符（API 端点路径、文件路径、代码符号、CLI 命令、数据库对象名）保留英文。
- **代码注释**：使用中文。
- **Git 提交信息**：使用中文。
- **文档**：使用中文。

## 前端样式约定

- **CSS-first 响应式**：显示/隐藏类响应式逻辑使用 UnoCSS 响应式变体（`sm:`、`md:`、`lg:` 等），不使用 JS `v-if="isMobile"` 控制 DOM 显示。`useResponsive` composable 仅用于 JS 行为逻辑（Sidebar overlay 状态、路由切换操作等）。
- **Shortcuts 优先**：高频复用的样式模式应封装为 UnoCSS shortcuts（`uno.config.ts`），避免在各组件 `<style scoped>` 中重复定义。已定义 shortcuts：`btn-primary`、`btn-secondary`、`btn-ghost`、`btn-new`、`btn-icon`、`card-surface`、`tag-pill`、`tag-ai`、`nav-item`、`nav-item-active`、`input-base`、`input-search`、`filter-group`、`filter-btn`、`filter-btn-active`、`select-base`。
- **Scoped CSS 仅保留三类**：Vue Transition 动画样式、`:deep()` 深度选择器、不适合原子类表达的复杂布局（>10 行）。
- **设计令牌不变**：`tokens.css` 中的 CSS 自定义属性是真理源，UnoCSS theme 映射到它。

## 常用命令

```bash
# 启动开发环境
docker compose up -d

# 运行数据库迁移
docker compose exec backend alembic upgrade head

# 后端安装依赖
cd backend && pip install -e .

# 前端开发服务器
cd frontend && npm run dev
```
