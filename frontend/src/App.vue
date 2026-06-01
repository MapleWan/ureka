<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from "vue";
import { useRoute, useRouter } from "vue-router";
import AppLayout from "@/components/layout/AppLayout.vue";
import GlobalSearchBar from "@/components/search/GlobalSearchBar.vue";
import BaseToast from "@/components/common/BaseToast.vue";
import ShortcutPanel from "@/components/common/ShortcutPanel.vue";
import { useSearchStore } from "@/stores/search";
import { useTheme } from "@/composables/useTheme";
import { useKeyboardShortcuts, initGlobalShortcutListener, destroyGlobalShortcutListener } from "@/composables/useKeyboardShortcuts";

const route = useRoute();
const router = useRouter();
const isBlankLayout = computed(() => route.meta.layout === "blank");
const searchStore = useSearchStore();

// 初始化主题（首次调用即完成初始化 + 监听）
useTheme();

// ── 快捷键系统 ────────────────────────────────────────────────────────────

const { registerAll } = useKeyboardShortcuts();
const shortcutPanelOpen = ref(false);

registerAll([
  {
    key: "k",
    ctrl: true,
    handler: () => searchStore.openOverlay(),
    description: "全局搜索",
    category: "搜索",
  },
  {
    key: "n",
    ctrl: true,
    handler: () => router.push("/notes?new=1"),
    description: "新建笔记",
    category: "笔记",
  },
  {
    key: "[",
    ctrl: true,
    handler: () => router.back(),
    description: "返回上一页",
    category: "导航",
  },
  {
    key: "?",
    handler: () => {
      shortcutPanelOpen.value = true;
    },
    description: "显示快捷键帮助",
    category: "帮助",
  },
]);

onMounted(() => {
  initGlobalShortcutListener();
});

onUnmounted(() => {
  destroyGlobalShortcutListener();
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
  <!-- 全局 Toast 通知 -->
  <BaseToast />
  <!-- 快捷键帮助面板 -->
  <ShortcutPanel
    :visible="shortcutPanelOpen"
    @close="shortcutPanelOpen = false"
  />
</template>
