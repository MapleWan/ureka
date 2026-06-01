<script setup lang="ts">
import { ref, provide, watch } from "vue";
import { useRoute } from "vue-router";
import SidebarNav from "./SidebarNav.vue";
import AppHeader from "./AppHeader.vue";
import { useResponsive } from "@/composables/useResponsive";

const route = useRoute();
const { isMobile } = useResponsive();

// Mobile sidebar overlay（JS 行为逻辑，不能用 CSS 替代）
const sidebarOpen = ref(false);

function toggleSidebar() {
  sidebarOpen.value = !sidebarOpen.value;
}

function closeSidebar() {
  sidebarOpen.value = false;
}

// 路由切换时自动关闭 mobile sidebar（JS 行为逻辑）
watch(
  () => route.fullPath,
  () => {
    if (isMobile.value) {
      sidebarOpen.value = false;
    }
  }
);

// 提供给子组件使用
provide("sidebarOpen", sidebarOpen);
provide("toggleSidebar", toggleSidebar);
</script>

<template>
  <div class="app-shell">
    <!-- Mobile backdrop overlay（v-if 为行为逻辑，保留） -->
    <Transition name="overlay-fade">
      <div
        v-if="isMobile && sidebarOpen"
        class="fixed inset-0 bg-overlay z-10"
        @click="closeSidebar"
      />
    </Transition>

    <!-- Sidebar（v-if 为行为逻辑，保留；响应式定位已内置在 SidebarNav 中） -->
    <Transition name="sidebar-slide">
      <SidebarNav v-if="!isMobile || sidebarOpen" />
    </Transition>

    <!-- Main area -->
    <div class="flex-1 flex flex-col min-w-0 h-screen overflow-hidden">
      <AppHeader @toggle-sidebar="toggleSidebar" />
      <main class="flex-1 overflow-y-auto overflow-x-hidden px-4 pb-4 sm:px-5 sm:pb-5 lg:px-6 lg:pb-6">
        <router-view v-slot="{ Component }">
          <Transition name="page-fade" mode="out-in">
            <component :is="Component" />
          </Transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<style scoped>
/* ─── Transitions（动画/过渡是 scoped CSS 保留场景之一） ─── */

/* Sidebar overlay fade */
.overlay-fade-enter-active,
.overlay-fade-leave-active {
  transition: opacity 200ms ease;
}
.overlay-fade-enter-from,
.overlay-fade-leave-to {
  opacity: 0;
}

/* Sidebar slide */
.sidebar-slide-enter-active,
.sidebar-slide-leave-active {
  transition: transform 250ms cubic-bezier(0.4, 0, 0.2, 1);
}
.sidebar-slide-enter-from,
.sidebar-slide-leave-to {
  transform: translateX(-100%);
}

/* Page transition */
.page-fade-enter-active,
.page-fade-leave-active {
  transition: opacity 200ms ease, transform 200ms ease;
}
.page-fade-enter-from {
  opacity: 0;
  transform: translateY(-4px);
}
.page-fade-leave-to {
  opacity: 0;
  transform: translateY(4px);
}
</style>
