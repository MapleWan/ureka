## ADDED Requirements

### Requirement: ureka tags 命令
系统 SHALL 实现 `ureka tags` 命令组，包含以下子命令：
- `ureka tags list`：列出当前用户所有标签，以 rich 表格展示（名称、颜色、关联笔记数）
- `ureka tags add <name>`：创建新标签，支持 `--color` 指定颜色（默认随机分配调色板颜色）、`--description` 添加描述

#### Scenario: 列出标签
- **WHEN** 用户执行 `ureka tags list`
- **THEN** 以 rich 表格展示所有标签，列：名称、颜色圆点、描述、关联笔记数
- **AND** 按名称字母排序

#### Scenario: 创建标签
- **WHEN** 用户执行 `ureka tags add "python" --color "#3776AB" --description "Python 相关笔记"`
- **THEN** 调用 POST /api/v1/tags 创建标签
- **AND** 显示 "✓ Tag 'python' created"

#### Scenario: 无标签时
- **WHEN** 用户尚无任何标签，执行 `ureka tags list`
- **THEN** 显示 "No tags yet. Create one with: ureka tags add <name>"

### Requirement: ureka stats 命令
系统 SHALL 实现 `ureka stats` 命令，展示知识库统计信息，使用 rich Panel 和 Table 美化输出。统计内容包括：
- 笔记总数、总字数、平均字数
- 标签总数、分类总数
- 附件总数
- 本月新增笔记数、本月编辑笔记数
- 标签云（按关联笔记数降序排列，最多展示 20 个）

#### Scenario: 查看知识库统计
- **WHEN** 用户执行 `ureka stats`
- **THEN** 以 rich Panel 卡片展示各统计指标
- **AND** 标签云以不同颜色和大小的文本展示（关联笔记多的标签更大更显眼）
