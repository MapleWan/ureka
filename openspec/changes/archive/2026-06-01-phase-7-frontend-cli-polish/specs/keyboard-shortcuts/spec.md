## ADDED Requirements

### Requirement: 快捷键注册系统
系统 SHALL 创建 `composables/useKeyboardShortcuts.ts`，提供声明式快捷键注册。每个快捷键定义包含：`key`（按键名）、`ctrl`/`meta`（修饰键，可选）、`handler`（回调函数）、`description`（中文描述，用于帮助面板展示）、`category`（分类，如 "导航"、"编辑"、"搜索"）。注册在全局 `window keydown` 事件中统一处理，输入框内（`input`、`textarea`、`[contenteditable]`）的按键事件不触发全局快捷键。

#### Scenario: 注册并触发快捷键
- **WHEN** 注册 `{ key: 'k', ctrl: true, handler: openSearch, description: '全局搜索' }`
- **AND** 用户在非输入区域按下 Ctrl+K
- **THEN** `openSearch` 回调被调用
- **AND** 浏览器默认行为被阻止

#### Scenario: 输入框内不触发全局快捷键
- **WHEN** 用户焦点在 `<input>` 或 `<textarea>` 中按下 Ctrl+K
- **THEN** 全局快捷键不触发，输入框正常接收按键

### Requirement: 快捷键帮助面板
系统 SHALL 实现 `ShortcutPanel.vue` 组件，当用户按下 `?` 键（无修饰键，且不在输入框内）时显示模态面板，列出所有已注册的快捷键，按 category 分组展示。面板通过 ESC 键或点击遮罩层关闭。

#### Scenario: 按 ? 唤起帮助面板
- **WHEN** 用户在非输入区域按下 `?` 键
- **THEN** 显示 ShortcutPanel 模态面板
- **AND** 面板以分类分组展示所有快捷键（如"导航"组：`Ctrl+K` 全局搜索、`Ctrl+N` 新建笔记）

#### Scenario: ESC 关闭帮助面板
- **WHEN** ShortcutPanel 打开且用户按下 ESC
- **THEN** 面板关闭

### Requirement: 核心快捷键定义
系统 SHALL 默认注册以下核心快捷键：

| 快捷键 | 分类 | 描述 |
|--------|------|------|
| `Ctrl+K` | 搜索 | 打开全局搜索弹层 |
| `Ctrl+N` | 笔记 | 新建笔记 |
| `Ctrl+S` | 笔记 | 保存当前笔记（编辑器内） |
| `?` | 帮助 | 显示快捷键帮助面板 |
| `Ctrl+[` | 导航 | 返回上一页 |

#### Scenario: Ctrl+N 新建笔记
- **WHEN** 用户在任意页面按下 Ctrl+N
- **THEN** 跳转到笔记编辑器新建页面
