import { onMounted, onUnmounted, ref } from "vue";

export interface Shortcut {
  key: string;
  ctrl?: boolean;
  meta?: boolean;
  shift?: boolean;
  handler: () => void;
  description: string;
  category: string;
}

const shortcuts = ref<Shortcut[]>([]);
let globalListener: ((e: KeyboardEvent) => void) | null = null;

function isInputFocused(): boolean {
  const tag = document.activeElement?.tagName?.toLowerCase();
  if (tag === "input" || tag === "textarea" || tag === "select") return true;
  const editable = document.activeElement?.getAttribute("contenteditable");
  if (editable === "true" || editable === "") return true;
  return false;
}

export function useKeyboardShortcuts() {
  function register(shortcut: Shortcut) {
    // 避免重复注册
    const exists = shortcuts.value.find(
      (s) => s.key === shortcut.key && s.ctrl === shortcut.ctrl && s.meta === shortcut.meta
    );
    if (!exists) {
      shortcuts.value.push(shortcut);
    }
  }

  function registerAll(list: Shortcut[]) {
    for (const s of list) register(s);
  }

  return {
    shortcuts,
    register,
    registerAll,
  };
}

/**
 * 初始化全局键盘监听（仅调用一次，在 App.vue 中）
 */
export function initGlobalShortcutListener() {
  if (globalListener) return;

  globalListener = (e: KeyboardEvent) => {
    // 忽略输入框内的快捷键（但 ? 和 Escape 除外）
    if (isInputFocused() && e.key !== "Escape") return;

    const mod = e.ctrlKey || e.metaKey;

    for (const s of shortcuts.value) {
      const keyMatch = e.key.toLowerCase() === s.key.toLowerCase();
      const ctrlMatch = (s.ctrl || s.meta || false) === mod;
      const shiftMatch = s.shift ? e.shiftKey : true;

      if (keyMatch && ctrlMatch && shiftMatch) {
        e.preventDefault();
        s.handler();
        return;
      }
    }
  };

  window.addEventListener("keydown", globalListener);
}

export function destroyGlobalShortcutListener() {
  if (globalListener) {
    window.removeEventListener("keydown", globalListener);
    globalListener = null;
  }
}
