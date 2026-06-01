<script setup lang="ts">
import { useRouter } from "vue-router";
const router = useRouter();
</script>

<template>
  <div class="not-found">
    <h1 class="nf-code">404</h1>
    <p class="nf-text">Page not found</p>
    <button class="nf-btn" @click="router.push('/')">Go Home</button>
  </div>
</template>

<style scoped>
.not-found {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
  text-align: center;
}
.nf-code {
  font-size: 6rem;
  font-weight: 700;
  color: var(--text-muted);
  letter-spacing: -0.04em;
}
.nf-text {
  margin-top: 8px;
  font-size: var(--fs-xl);
  color: var(--text-secondary);
}
.nf-btn {
  margin-top: 24px;
  padding: 10px 24px;
  background: var(--accent);
  color: #ffffff;
  border-radius: var(--radius-sm);
  font-weight: 500;
  cursor: pointer;
  transition: filter var(--transition-fast);
}
.nf-btn:hover {
  filter: brightness(1.1);
}
</style>
