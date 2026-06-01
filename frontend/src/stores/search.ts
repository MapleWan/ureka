import { defineStore } from "pinia";
import { ref, computed } from "vue";
import api from "@/utils/api";
import type { Note } from "@/types";

export interface SearchResult {
  items: Note[];
  total: number;
  page: number;
  page_size: number;
}

const HISTORY_KEY = "ureka_search_history";
const MAX_HISTORY = 10;

function loadHistory(): string[] {
  try {
    const raw = localStorage.getItem(HISTORY_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

function saveHistory(history: string[]) {
  localStorage.setItem(HISTORY_KEY, JSON.stringify(history.slice(0, MAX_HISTORY)));
}

export const useSearchStore = defineStore("search", () => {
  const query = ref("");
  const results = ref<Note[]>([]);
  const total = ref(0);
  const page = ref(1);
  const pageSize = ref(20);
  const loading = ref(false);
  const error = ref<string | null>(null);
  const searchHistory = ref<string[]>(loadHistory());
  const isOverlayOpen = ref(false);

  const hasResults = computed(() => results.value.length > 0);
  const isEmpty = computed(() => !loading.value && !error.value && query.value && results.value.length === 0);

  async function search(q?: string) {
    if (q !== undefined) {
      query.value = q;
    }
    const qq = query.value;
    if (!qq || !qq.trim()) return;

    loading.value = true;
    error.value = null;
    try {
      const data = await api.get<SearchResult>("/search", {
        q: qq.trim(),
        page: String(page.value),
        page_size: String(pageSize.value),
      });
      results.value = data.items;
      total.value = data.total;
      page.value = data.page;

      // 添加到搜索历史
      addToHistory(qq.trim());
    } catch (e: unknown) {
      error.value = e instanceof Error ? e.message : "搜索失败";
      results.value = [];
      total.value = 0;
    } finally {
      loading.value = false;
    }
  }

  function setPage(p: number) {
    page.value = p;
    search();
  }

  function setQuery(q: string) {
    query.value = q;
    page.value = 1;
  }

  function clearResults() {
    query.value = "";
    results.value = [];
    total.value = 0;
    page.value = 1;
    error.value = null;
  }

  function addToHistory(q: string) {
    const idx = searchHistory.value.indexOf(q);
    if (idx !== -1) {
      searchHistory.value.splice(idx, 1);
    }
    searchHistory.value.unshift(q);
    if (searchHistory.value.length > MAX_HISTORY) {
      searchHistory.value = searchHistory.value.slice(0, MAX_HISTORY);
    }
    saveHistory(searchHistory.value);
  }

  function removeFromHistory(q: string) {
    const idx = searchHistory.value.indexOf(q);
    if (idx !== -1) {
      searchHistory.value.splice(idx, 1);
      saveHistory(searchHistory.value);
    }
  }

  function clearHistory() {
    searchHistory.value = [];
    localStorage.removeItem(HISTORY_KEY);
  }

  function openOverlay() {
    isOverlayOpen.value = true;
  }

  function closeOverlay() {
    isOverlayOpen.value = false;
  }

  return {
    query,
    results,
    total,
    page,
    pageSize,
    loading,
    error,
    searchHistory,
    isOverlayOpen,
    hasResults,
    isEmpty,
    search,
    setPage,
    setQuery,
    clearResults,
    addToHistory,
    removeFromHistory,
    clearHistory,
    openOverlay,
    closeOverlay,
  };
});
