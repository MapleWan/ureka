<script setup lang="ts">
import SidebarNav from "./SidebarNav.vue";
import AppHeader from "./AppHeader.vue";
</script>

<template>
  <div class="app-shell">
    <SidebarNav />
    <div class="main-area">
      <AppHeader />
      <main class="content-area">
        <router-view />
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
  padding: 24px;
}
</style>
