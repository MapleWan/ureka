<script setup lang="ts">
import { onMounted, computed } from "vue";
import { useRoute } from "vue-router";
import AppLayout from "@/components/layout/AppLayout.vue";

const route = useRoute();
const isBlankLayout = computed(() => route.meta.layout === "blank");

// Initialize theme from localStorage or system preference
onMounted(() => {
  const saved = localStorage.getItem("theme");
  if (saved && (saved === "light" || saved === "dark")) {
    document.documentElement.setAttribute("data-theme", saved);
  } else if (!saved) {
    // Check system preference
    const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
    document.documentElement.setAttribute("data-theme", prefersDark ? "dark" : "light");
  }
});
</script>

<template>
  <router-view v-if="isBlankLayout" />
  <AppLayout v-else />
</template>
