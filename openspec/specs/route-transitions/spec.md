## ADDED Requirements

### Requirement: 路由过渡动画
系统 SHALL 在 `AppLayout.vue` 中为 `<router-view>` 添加 `<Transition>` 包裹，实现页面切换 fade + 轻微位移动画。动画使用 CSS transition，持续时间 200ms，easing 为 `ease`。

#### Scenario: 页面切换淡入淡出
- **WHEN** 用户从笔记列表页导航到编辑器
- **THEN** 旧页面淡出（opacity 1→0，translateY 0→4px），持续 200ms
- **AND** 新页面淡入（opacity 0→1，translateY -4px→0），持续 200ms
- **AND** 过渡模式为 `out-in`（旧页面先完全离开，新页面再进入）

#### Scenario: 同路由参数变化不触发过渡
- **WHEN** 用户从 `/notes/1` 导航到 `/notes/2`（同一路由组件，参数变化）
- **THEN** Transition 不触发（或使用极短的交叉淡入淡出），数据直接更新
