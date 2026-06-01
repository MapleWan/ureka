# CLAUDE.md

## 项目概述

ureka — 发现式个人知识库，技术栈：FastAPI + Vue 3 + PostgreSQL + Redis。

## 语言约定

- **OpenSpec 产物文件**（proposal.md、design.md、specs/*.md、tasks.md）必须使用中文撰写。章节标题、需求描述、场景说明均使用中文；技术标识符（API 端点路径、文件路径、代码符号、CLI 命令、数据库对象名）保留英文。
- **代码注释**：使用中文。
- **Git 提交信息**：使用中文。
- **文档**：使用中文。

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
