<script setup lang="ts">
import { ref, provide, watch } from "vue";
import { useRoute } from "vue-router";
import SidebarNav from "./SidebarNav.vue";
import AppHeader from "./AppHeader.vue";
import { useResponsive } from "@/composables/useResponsive";

const route = useRoute();
const { isMobile, isTablet } = useResponsive();

// Mobile sidebar overlay
const sidebarOpen = ref(false);

function toggleSidebar() {
  sidebarOpen.value = !sidebarOpen.value;
}

function closeSidebar() {
  sidebarOpen.value = false;
}

// 路由切换时自动关闭 mobile sidebar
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
    <!-- Mobile backdrop overlay -->
    <Transition name="overlay-fade">
      <div
        v-if="isMobile && sidebarOpen"
        class="sidebar-overlay"
        @click="closeSidebar"
      />
    </Transition>

    <!-- Sidebar -->
    <Transition name="sidebar-slide">
      <SidebarNav v-if="!isMobile || sidebarOpen" :class="{ 'sidebar-overlay-mode': isMobile }" />
    </Transition>

    <!-- Main area -->
    <div class="main-area">
      <AppHeader @toggle-sidebar="toggleSidebar" />
      <main class="content-area" :class="{ 'content-mobile': isMobile, 'content-tablet': isTablet }">
        <!-- Route transition -->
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
.app-shell {
  display: flex;
  height: 100vh;
  width: 100vw;
  overflow: hidden;
}

.sidebar-overlay {
  position: fixed;
  inset: 0;
  background: var(--overlay-bg);
  z-index: 15;
}

.sidebar-overlay-mode {
  position: fixed !important;
  top: 0;
  left: 0;
  z-index: 20;
}

.main-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  height: 100vh;
  overflow: hidden;
}

.content-area {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 0 24px 24px;
}

.content-tablet {
  padding: 0 20px 20px;
}

.content-mobile {
  padding: 0 16px 16px;
}

/* ─── Transitions ─── */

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
