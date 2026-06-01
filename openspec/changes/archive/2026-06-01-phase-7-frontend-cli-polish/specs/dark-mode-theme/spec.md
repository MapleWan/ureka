## ADDED Requirements

### Requirement: 主题模式切换
系统 SHALL 支持三种主题模式：Light（浅色）、Dark（深色）、Auto（跟随系统）。用户通过 Header 中的主题切换按钮循环切换三种模式，当前模式通过图标和 tooltip 指示。

#### Scenario: 切换到深色模式
- **WHEN** 用户在 Light 模式下点击主题切换按钮
- **THEN** `<html>` 的 `data-theme` 属性变为 `"dark"`
- **AND** 所有组件颜色即时切换到深色主题
- **AND** localStorage 中 `theme` 值保存为 `"dark"`

#### Scenario: 切换到 Auto 模式
- **WHEN** 用户在 Dark 模式下点击主题切换按钮
- **THEN** `data-theme` 属性变为 `"auto"`
- **AND** 系统根据 `prefers-color-scheme` 媒体查询自动决定实际主题
- **AND** 按钮图标指示当前为 Auto 模式

#### Scenario: Auto 模式跟随系统切换
- **WHEN** 主题设置为 Auto 且用户操作系统切换为深色模式
- **THEN** 应用自动切换为深色主题，无需刷新页面
- **AND** 当系统切回浅色模式时，应用自动切回浅色

### Requirement: 主题持久化
系统 SHALL 将用户选择的主题模式持久化到 localStorage，key 为 `theme`，值为 `light`、`dark` 或 `auto`。页面加载时读取该值并应用对应主题，若未设置则默认为 `auto`。

#### Scenario: 刷新页面保持主题
- **WHEN** 用户已选择 Dark 模式并刷新页面
- **THEN** 页面加载后 `data-theme` 为 `"dark"`
- **AND** 主题切换按钮显示 Dark 模式对应图标

#### Scenario: 首次访问默认 Auto
- **WHEN** 用户首次访问且 localStorage 中无 `theme` 值
- **THEN** 应用默认使用 Auto 模式，跟随系统主题

### Requirement: 暗色模式 CSS 变量完整性
系统 SHALL 确保所有 UI 组件在 Light 和 Dark 主题下均有正确的 CSS 变量值，包括但不限于：`--bg-default`、`--bg-surface`、`--bg-hover`、`--bg-active`、`--text-primary`、`--text-secondary`、`--text-muted`、`--border-default`、`--border-subtle`、`--shadow-sm`、`--shadow-md`、`--shadow-lg`。

#### Scenario: 暗色模式下组件颜色正确
- **WHEN** 切换至 Dark 模式
- **THEN** Sidebar 背景为深色，文字为浅色
- **AND** 卡片背景为深色表面色，阴影在深色背景下可见
- **AND** 输入框、按钮、标签等组件颜色协调
- **AND** Toast 通知在深色背景下可读
