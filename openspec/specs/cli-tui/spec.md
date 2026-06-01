## ADDED Requirements

### Requirement: CLI TUI 交互式主菜单
系统 SHALL 实现当用户执行 `ureka`（无参数）时，进入交互式 TUI 主菜单。使用 rich 的 Live/Layout 渲染，支持键盘导航。菜单项包括：
- 📝 新建笔记 (n)
- 📋 笔记列表 (l)
- 🔍 搜索笔记 (s)
- 📅 每日笔记 (d)
- 🏷️ 管理标签 (t)
- 📊 知识库统计 (st)
- 📤 导出数据 (e)
- ⚙️ 设置 (cfg)
- ❌ 退出 (q)

#### Scenario: 无参数启动进入 TUI
- **WHEN** 用户在终端执行 `ureka`
- **THEN** 终端清屏并显示 rich 渲染的菜单面板
- **AND** 菜单标题显示 "ureka — 发现式个人知识库"
- **AND** 底部提示 "↑↓ 选择 Enter 确认 q 退出"

#### Scenario: 键盘导航
- **WHEN** TUI 菜单显示时用户按 ↑/↓ 键
- **THEN** 高亮选中项随之移动
- **AND** 按 Enter 执行选中项对应功能
- **AND** 按 q 退出 TUI

#### Scenario: 终端不支持时降级
- **WHEN** 终端不支持 rich Live 模式（如非 TTY 输出）
- **THEN** 显示纯文本菜单列表，提示用户输入对应字母选择

### Requirement: CLI 输出美化统一
系统 SHALL 统一所有 CLI 命令的输出风格，使用以下 rich 组件：
- 表格数据使用 `rich.table.Table`
- 成功/信息提示使用 `rich.panel.Panel` + 绿色/蓝色边框
- 错误提示使用 `rich.panel.Panel` + 红色边框
- 进度操作使用 `rich.progress.Progress`
- 笔记内容展示使用 `rich.markdown.Markdown`

#### Scenario: 统一的错误输出
- **WHEN** 任何 CLI 命令执行遇到错误（网络错误、API 错误等）
- **THEN** 以红色 Panel 展示错误信息，格式：`✗ Error: <message>`

#### Scenario: 统一的成功输出
- **WHEN** 命令执行成功（如创建笔记、创建标签）
- **THEN** 以绿色 Panel 或绿色勾号展示成功信息，格式：`✓ <action> <resource>`
