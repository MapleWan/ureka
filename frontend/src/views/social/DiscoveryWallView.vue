<script setup lang="ts">
import { onMounted } from "vue";
import { useRouter } from "vue-router";
import { useDiscoveryStore } from "@/stores/discovery";
import RediscoverCard from "@/components/discovery/RediscoverCard.vue";
import ResonateMasonry from "@/components/discovery/ResonateMasonry.vue";
import RandomEncounterCard from "@/components/discovery/RandomEncounterCard.vue";

const router = useRouter();
const store = useDiscoveryStore();

onMounted(() => {
  store.fetchAll();
});

function handleRefreshRandom() {
  const excludeIds = store.randomEncounter ? [store.randomEncounter.id] : [];
  store.fetchRandomEncounter(1, excludeIds);
}
</script>

<template>
  <div class="discovery-wall">
    <!-- 标题区 -->
    <header class="discovery-header">
      <h1 class="page-heading">🔍 发现</h1>
      <p class="page-description">AI 帮你重新遇见遗忘的知识，发现隐藏的关联</p>
    </header>

    <!-- 今日重发现 -->
    <section class="discovery-section">
      <h2 class="section-title">
        <span class="section-icon">📋</span> 今日重发现
        <span class="section-badge">{{ store.rediscoverItems.length }} 篇</span>
      </h2>
      <p class="section-desc">遗忘已久的笔记，值得再次回顾</p>

      <div v-if="store.loading" class="skeleton-grid">
        <div v-for="i in 3" :key="i" class="skeleton-card card-surface" />
      </div>

      <div v-else-if="store.rediscoverItems.length === 0" class="empty-state card-surface">
        <p>暂无推荐，多写几篇笔记后我会在这里帮你发现惊喜 ✨</p>
      </div>

      <div v-else class="rediscover-list">
        <RediscoverCard
          v-for="item in store.rediscoverItems"
          :key="item.id"
          :item="item"
          @click="router.push(`/notes/${item.id}`)"
        />
      </div>
    </section>

    <!-- 灵感瀑布流 -->
    <section class="discovery-section">
      <h2 class="section-title">
        <span class="section-icon">💡</span> 灵感共振
        <span class="section-badge">AI 推荐</span>
      </h2>
      <p class="section-desc">语义相似的笔记，可能隐藏着你意想不到的关联</p>
      <ResonateMasonry />
    </section>

    <!-- 随机邂逅 -->
    <section class="discovery-section">
      <h2 class="section-title">
        <span class="section-icon">🎲</span> 随机邂逅
      </h2>
      <p class="section-desc">不期而遇的知识碎片</p>

      <RandomEncounterCard
        v-if="store.randomEncounter"
        :item="store.randomEncounter"
        @refresh="handleRefreshRandom"
        @click="router.push(`/notes/${store.randomEncounter!.id}`)"
      />

      <div v-else-if="!store.loading" class="empty-state card-surface">
        <p>知识库还是空的，快去写第一篇笔记吧！📝</p>
      </div>
    </section>
  </div>
</template>

<style scoped>
.discovery-wall {
  max-width: 960px;
  margin: 0 auto;
  padding: 24px 32px;
}

.discovery-header {
  margin-bottom: 32px;
}

.page-heading {
  font-size: var(--fs-5xl);
  font-weight: 600;
  letter-spacing: -0.96px;
  line-height: var(--lh-tight);
  color: var(--text-primary);
  margin: 0;
}

.page-description {
  margin-top: 8px;
  color: var(--text-muted);
  font-size: var(--fs-base);
}

.discovery-section {
  margin-bottom: 40px;
}

.section-title {
  font-size: var(--fs-2xl);
  font-weight: 600;
  color: var(--text-primary);
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 0 4px;
}

.section-icon {
  font-size: var(--fs-xl);
}

.section-badge {
  font-size: var(--fs-xs);
  font-weight: 500;
  color: var(--color-amber-700);
  background: var(--color-amber-100);
  padding: 2px 10px;
  border-radius: 999px;
}

.section-desc {
  color: var(--text-muted);
  font-size: var(--fs-sm);
  margin: 0 0 16px;
}

.rediscover-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.skeleton-grid {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.skeleton-card {
  height: 100px;
  border-radius: var(--radius-lg);
  animation: pulse 1.5s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.empty-state {
  text-align: center;
  padding: 32px;
  border-radius: var(--radius-lg);
  color: var(--text-muted);
  font-size: var(--fs-sm);
}

@media (max-width: 640px) {
  .discovery-wall {
    padding: 16px;
  }
}
</style>
