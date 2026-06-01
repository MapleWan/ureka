import { ref, onMounted, onUnmounted } from "vue";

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
