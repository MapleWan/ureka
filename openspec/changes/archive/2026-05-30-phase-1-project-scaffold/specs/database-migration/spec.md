# Database Migration Specification

## ADDED Requirements

### Requirement: Alembic 迁移工具初始化
系统 SHALL 初始化 Alembic 数据库迁移工具，配置为异步模式，并关联 SQLAlchemy 2.0 async engine，从环境变量读取数据库连接信息。

#### Scenario: Alembic 目录结构正确
- **WHEN** 执行 `alembic init` 后
- **THEN** `backend/alembic/` 目录包含 `env.py`、`versions/`、`script.py.mako` 模板
- **AND** `backend/alembic.ini` 配置文件存在

#### Scenario: Alembic 数据库连接正常
- **WHEN** 执行 `alembic current`
- **AND** PostgreSQL 服务可用且 `.env` 配置正确
- **THEN** Alembic 成功连接数据库并显示当前版本状态

#### Scenario: 迁移执行成功
- **WHEN** 执行 `alembic upgrade head`
- **THEN** 所有待执行的迁移脚本按顺序成功运行
- **AND** 数据库 schema 更新为最新版本

#### Scenario: 迁移版本回滚
- **WHEN** 执行 `alembic downgrade -1`
- **THEN** 最近一次的迁移被回滚
- **AND** 数据库 schema 恢复到前一版本

### Requirement: Users 表初始迁移
系统 SHALL 创建 users 表的初始迁移脚本，包含字段：`id`（UUID 主键）、`username`（唯一，非空）、`email`（唯一，非空）、`password_hash`（非空）、`is_active`（布尔，默认 true）、`created_at`（UTC 时间戳）、`updated_at`（UTC 时间戳，自动更新）。

#### Scenario: 迁移执行后 users 表创建
- **WHEN** 执行 `alembic upgrade head` 运行初始迁移
- **THEN** 数据库中 `users` 表被成功创建
- **AND** 所有字段类型和约束正确

#### Scenario: 迁移回滚后 users 表删除
- **WHEN** 执行 `alembic downgrade -1`
- **THEN** `users` 表被成功删除

#### Scenario: 重复迁移幂等
- **WHEN** 所有迁移已是最新
- **THEN** 再次执行 `alembic upgrade head` 不产生错误
- **AND** 数据库 schema 不变
