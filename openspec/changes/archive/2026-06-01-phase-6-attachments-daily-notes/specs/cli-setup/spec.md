# CLI Setup Specification (Delta)

## ADDED Requirements

### Requirement: 每日笔记 CLI 命令
系统 SHALL 在 `backend/app/cli/commands/daily.py` 实现 `ureka daily` 命令组，支持按日期获取或创建每日笔记。不传参数时使用今天的日期。通过 `$EDITOR` 环境变量指定的编辑器打开编辑内容（与 `ureka notes edit` 模式一致）。

#### Scenario: 打开今天的每日笔记
- **WHEN** 用户执行 `ureka daily`
- **THEN** CLI 向 GET /api/v1/daily?date=<today> 发送请求
- **AND** 若存在则显示内容（rich 格式化）
- **AND** 若不存在则显示 "No daily note for <today>. Create one?"

#### Scenario: 打开指定日期的每日笔记
- **WHEN** 用户执行 `ureka daily 2026-06-01`
- **THEN** CLI 向 GET /api/v1/daily?date=2026-06-01 发送请求
- **AND** 显示该日期的笔记内容

#### Scenario: 编辑每日笔记
- **WHEN** 用户执行 `ureka daily --edit`
- **THEN** CLI 获取笔记内容，打开 `$EDITOR` 进行编辑
- **AND** 保存后通过 PUT /api/v1/daily?date=<date> 更新

#### Scenario: 创建每日笔记
- **WHEN** 用户执行 `ureka daily 2026-06-01 --content "# My Day" --mood happy`
- **THEN** CLI 向 PUT /api/v1/daily?date=2026-06-01 发送请求
- **AND** 显示 "✓ Created daily note for 2026-06-01"

#### Scenario: 未配置 API Key
- **WHEN** 用户未运行过 `ureka setup`
- **THEN** 提示 "Run 'ureka setup' first to configure" 并退出
