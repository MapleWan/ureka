## ADDED Requirements

### Requirement: Toast Store 状态管理
系统 SHALL 创建 `stores/toast.ts` Pinia store，管理 Toast 消息队列。每条消息包含 `id`（自增数字）、`type`（`info` | `success` | `warning` | `error`）、`message`（字符串）、`duration`（显示时长，默认 3000ms）。Store 提供 `addToast(type, message, duration?)` 添加消息和自动移除逻辑。

#### Scenario: 添加并自动移除 Toast
- **WHEN** 调用 `toastStore.addToast("success", "保存成功")`
- **THEN** Toast 消息出现在页面右上角
- **AND** 3000ms 后消息自动消失

#### Scenario: 多条 Toast 堆叠
- **WHEN** 连续触发 3 条 Toast 消息
- **THEN** 3 条消息从右上角向下堆叠排列
- **AND** 每条消息独立计时，到期后各自消失

### Requirement: useToast Composable
系统 SHALL 创建 `composables/useToast.ts`，提供便捷的 Toast 调用方法：`toast.info(msg)`、`toast.success(msg)`、`toast.warning(msg)`、`toast.error(msg)`，内部调用 Toast store 的 `addToast` 方法。

#### Scenario: 组件中使用 Toast
- **WHEN** 组件中调用 `const toast = useToast(); toast.success("操作成功")`
- **THEN** 屏幕右上角显示绿色左边框的成功提示

### Requirement: BaseToast 组件重构
系统 SHALL 重构 `BaseToast.vue` 组件，从 Toast store 读取消息列表（而非通过全局 `window.__ureka_toast`），移除 `window.__ureka_toast` 全局变量。保持现有 UI 样式（右上角固定定位、TransitionGroup 动画、四种类型的左边框颜色）不变。

#### Scenario: Toast 视觉保持
- **WHEN** 触发不同类型的 Toast（success/error/warning/info）
- **THEN** 每种类型显示对应左边框颜色和图标
- **AND** 进入/离开动画与重构前一致

### Requirement: 全局 Toast 挂载
系统 SHALL 在 `App.vue` 中挂载 `BaseToast` 组件，确保在任何页面都能显示 Toast 通知。

#### Scenario: Toast 跨页面可见
- **WHEN** 用户在 Settings 页面触发 Toast
- **THEN** Toast 正常显示在屏幕右上角
- **AND** 切换到其他页面时 Toast 依然可见（如果尚未过期）
