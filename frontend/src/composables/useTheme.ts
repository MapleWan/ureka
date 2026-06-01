import { ref, computed, onMounted, onUnmounted } from "vue";

type ThemeMode = "light" | "dark" | "auto";

const THEME_KEY = "theme";
const DATA_ATTR = "data-theme";

// 全局单例状态，确保跨组件共享
const currentTheme = ref<ThemeMode>("auto");
const systemDark = ref(false);
let mediaQuery: MediaQueryList | null = null;
let initialized = false;

function applyResolvedTheme(mode: ThemeMode) {
  if (mode === "auto") {
    const resolved = systemDark.value ? "dark" : "light";
    document.documentElement.setAttribute(DATA_ATTR, resolved);
  } else {
    document.documentElement.setAttribute(DATA_ATTR, mode);
  }
}

function onSystemChange(e: MediaQueryListEvent) {
  systemDark.value = e.matches;
  if (currentTheme.value === "auto") {
    applyResolvedTheme("auto");
  }
}

export function useTheme() {
  if (!initialized) {
    initialized = true;

    // 初始化 systemDark
    mediaQuery = window.matchMedia("(prefers-color-scheme: dark)");
    systemDark.value = mediaQuery.matches;
    mediaQuery.addEventListener("change", onSystemChange);

    // 读取持久化主题
    const saved = localStorage.getItem(THEME_KEY);
    if (saved === "light" || saved === "dark" || saved === "auto") {
      currentTheme.value = saved;
    }
    // 默认 auto，无需设置

    applyResolvedTheme(currentTheme.value);
  }

  const resolvedTheme = computed<"light" | "dark">(() => {
    if (currentTheme.value === "auto") {
      return systemDark.value ? "dark" : "light";
    }
    return currentTheme.value;
  });

  function setTheme(mode: ThemeMode) {
    currentTheme.value = mode;
    localStorage.setItem(THEME_KEY, mode);
    applyResolvedTheme(mode);
  }

  function toggleTheme() {
    // 三态循环：light → dark → auto → light
    const order: ThemeMode[] = ["light", "dark", "auto"];
    const idx = order.indexOf(currentTheme.value);
    const next = order[(idx + 1) % order.length];
    setTheme(next);
  }

  return {
    currentTheme,
    resolvedTheme,
    systemDark,
    setTheme,
    toggleTheme,
  };
}
