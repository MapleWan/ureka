import { ref, onMounted, onUnmounted } from "vue";

/**
 * 响应式断点 composable（全局单例）
 *
 * ⚠️ 职责约束：此 composable 仅用于 JS 行为逻辑，例如：
 *   - Sidebar overlay 的打开/关闭状态管理
 *   - 路由切换时自动关闭 mobile sidebar
 *   - 编辑器侧面板默认折叠状态
 *
 * 显示/隐藏类样式控制请使用 UnoCSS 响应式变体（sm: / md: / lg:），
 * 不要使用 v-if="isMobile" 控制 DOM 的显示隐藏。
 */

const MOBILE_BP = 640;
const TABLET_BP = 1024;

// 全局单例
const isMobile = ref(false);
const isTablet = ref(false);
const isDesktop = ref(true);
let initialized = false;

function update() {
  const w = window.innerWidth;
  isMobile.value = w < MOBILE_BP;
  isTablet.value = w >= MOBILE_BP && w < TABLET_BP;
  isDesktop.value = w >= TABLET_BP;
}

export function useResponsive() {
  if (!initialized) {
    initialized = true;
    update();
    window.addEventListener("resize", update);
  }

  return {
    isMobile,
    isTablet,
    isDesktop,
    MOBILE_BP,
    TABLET_BP,
  };
}
