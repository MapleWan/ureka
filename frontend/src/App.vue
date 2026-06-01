<script setup lang="ts">
import { onMounted, onUnmounted, computed } from "vue";
import { useRoute } from "vue-router";
import AppLayout from "@/components/layout/AppLayout.vue";
import GlobalSearchBar from "@/components/search/GlobalSearchBar.vue";
import { useSearchStore } from "@/stores/search";

const route = useRoute();
const isBlankLayout = computed(() => route.meta.layout === "blank");
const searchStore = useSearchStore();

// 全局 Ctrl+K / Cmd+K 快捷键
function onGlobalKeyDown(e: KeyboardEvent) {
  if ((e.ctrlKey || e.metaKey) && e.key === "k") {
    e.preventDefault();
    searchStore.openOverlay();
  }
}

onMounted(() => {
  window.addEventListener("keydown", onGlobalKeyDown);
});

onUnmounted(() => {
  window.removeEventListener("keydown", onGlobalKeyDown);
});

// 初始化主题
onMounted(() => {
  const saved = localStorage.getItem("theme");
  if (saved && (saved === "light" || saved === "dark")) {
    document.documentElement.setAttribute("data-theme", saved);
  } else if (!saved) {
    const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    document.documentElement.setAttribute("data-theme", prefersDark ? "dark" : "light");
  }
});
</script>

<template>
  <router-view v-if="isBlankLayout" />
  <AppLayout v-else />
  <!-- 全局搜索弹层 -->
  <GlobalSearchBar
    :visible="searchStore.isOverlayOpen"
    @close="searchStore.closeOverlay()"
  />
</template>
