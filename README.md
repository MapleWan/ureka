# ureka — 发现式个人知识库

> 以 Markdown 为基石，以 AI 为引擎的发现式个人知识库系统。
>
> 名字取自阿基米德的「Eureka!（我找到了！）」——核心理念不是「存储」，而是「发现与重发现」。

## 技术栈

| 层 | 技术 |
|------|------|
| **Backend** | Python 3.11+, FastAPI, SQLAlchemy 2.0 (async), Alembic |
| **Frontend** | Vue 3, TypeScript, Vite, Pinia, UnoCSS |
| **Database** | PostgreSQL 16 + pgvector |
| **Cache** | Redis 7 |
| **Deploy** | Docker Compose |

## 快速开始

### 前置要求

- [Docker](https://docs.docker.com/get-docker/) & Docker Compose
- 可选：[Node.js 20+](https://nodejs.org/) / [Python 3.11+](https://www.python.org/)（非 Docker 本地运行）

### 1. 克隆项目

```bash
git clone <repo-url>
cd ureka
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，按需修改配置
```

### 3. 启动开发环境

```bash
docker compose up -d
```

首次启动会自动：
- 拉取 PostgreSQL 16 + pgvector、Redis 7 镜像
- 构建 Backend（FastAPI）和 Frontend（Vue 3）开发容器
- 创建数据卷并初始化数据库

### 4. 运行数据库迁移

```bash
docker compose exec backend alembic upgrade head
```

### 5. 访问

| 服务 | 地址 |
|------|------|
| **Web UI** | http://localhost:5173 |
| **Swagger API Docs** | http://localhost:8000/docs |
| **Health Check** | http://localhost:8000/health |

### 6. CLI（本地运行）

```bash
cd backend
pip install -e .
ureka setup
```

## 目录结构

```
ureka/
├── backend/                  # Python FastAPI 后端
│   ├── app/
│   │   ├── main.py           # 应用入口
│   │   ├── config.py         # 配置管理
│   │   ├── database.py       # 数据库连接
│   │   ├── api/              # API 路由
│   │   ├── models/           # SQLAlchemy 数据模型
│   │   ├── schemas/          # Pydantic 数据校验
│   │   ├── core/             # 核心工具（日志、异常处理）
│   │   └── services/         # 业务逻辑层
│   └── alembic/              # 数据库迁移
├── frontend/                 # Vue 3 + TypeScript 前端
│   └── src/
│       ├── router/           # Vue Router 路由
│       ├── stores/           # Pinia 状态管理
│       ├── views/            # 页面组件
│       ├── components/       # UI 组件
│       ├── styles/           # 设计 Token CSS 变量
│       ├── types/            # TypeScript 类型定义
│       └── utils/            # 工具函数
├── docs/                     # 项目文档
├── prototype/                # HTML/CSS/JS 交互原型（UI 参考）
├── docker-compose.yml        # Docker 开发环境编排
├── .env.example              # 环境变量模板
└── DESIGN.md                 # 设计系统规格
```

## 设计系统

ureka 采用 Vercel Light + Linear Dark 双主题设计系统。详见 [DESIGN.md](./DESIGN.md)。

## 开发状态

- [x] Phase 0: 需求分析与设计（需求规格说明书、开发计划、UI 原型）
- [x] Phase 1: 项目基础搭建（进行中）
- [x] Phase 2-8: 参见 [开发计划书](docs/development-plan.md)
- [ ] Phase 9: 详细测试

## License

Apache