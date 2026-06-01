import { ref, computed } from "vue";
import zhCN from "@/locales/zh-CN";
import en from "@/locales/en";

type Locale = "zh-CN" | "en";

const LOCALE_KEY = "locale";

// 全局单例
const currentLocale = ref<Locale>("zh-CN");
let initialized = false;

const messages: Record<Locale, Record<string, any>> = {
  "zh-CN": zhCN,
  en,
};

function initLocale() {
  if (initialized) return;
  initialized = true;
  const saved = localStorage.getItem(LOCALE_KEY);
  if (saved === "zh-CN" || saved === "en") {
    currentLocale.value = saved;
  }
}

export function useLanguage() {
  initLocale();

  function t(key: string, params?: Record<string, string | number>): string {
    const keys = key.split(".");
    let result: any = messages[currentLocale.value];
    for (const k of keys) {
      result = result?.[k];
    }
    if (typeof result !== "string") {
      // fallback to English
      result = messages.en;
      for (const k of keys) {
        result = result?.[k];
      }
      if (typeof result !== "string") return key;
    }
    if (params) {
      return Object.entries(params).reduce(
        (s, [k, v]) => s.replace(`{${k}}`, String(v)),
        result
      );
    }
    return result;
  }

  function setLocale(locale: Locale) {
    currentLocale.value = locale;
    localStorage.setItem(LOCALE_KEY, locale);
  }

  const locale = computed(() => currentLocale.value);

  return { t, locale, setLocale };
}
