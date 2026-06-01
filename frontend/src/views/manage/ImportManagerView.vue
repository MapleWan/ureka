<script setup lang="ts">
import { ref, onMounted } from "vue";
import EmptyState from "@/components/common/EmptyState.vue";
import SkeletonCard from "@/components/common/SkeletonCard.vue";
import api from "@/utils/api";

interface ImportRecord {
  id: string;
  filename: string;
  status: "pending" | "processing" | "completed" | "failed";
  notes_count: number;
  error_message?: string;
  created_at: string;
}

const records = ref<ImportRecord[]>([]);
const loading = ref(true);
const error = ref<string | null>(null);

const statusConfig: Record<string, { label: string; class: string }> = {
  pending: { label: "Pending", class: "status-pending" },
  processing: { label: "Processing", class: "status-processing" },
  completed: { label: "Completed", class: "status-completed" },
  failed: { label: "Failed", class: "status-failed" },
};

async function fetchImports() {
  loading.value = true;
  error.value = null;
  try {
    const res = await api.get("/imports");
    records.value = res.data.data || [];
  } catch (e: any) {
    error.value = e?.response?.data?.message || e.message || "Failed to load import records";
  } finally {
    loading.value = false;
  }
}

function formatDate(d: string) {
  return new Date(d).toLocaleDateString("zh-CN", {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
}

onMounted(fetchImports);
</script>

<template>
  <div class="import-page">
    <header class="page-header">
      <h1 class="page-title">Import Manager</h1>
      <p class="page-desc">Track your Markdown import history and status.</p>
    </header>

    <!-- Loading -->
    <SkeletonCard v-if="loading" :count="3" />

    <!-- Error -->
    <div v-else-if="error" class="error-state">
      <p class="error-text">{{ error }}</p>
      <button class="retry-btn" @click="fetchImports">Retry</button>
    </div>

    <!-- Empty -->
    <EmptyState
      v-else-if="records.length === 0"
      icon="📥"
      title="No import records"
      description="You can import Markdown files via the CLI tool to migrate your notes into ureka."
    />

    <!-- Records -->
    <div v-else class="records-list">
      <div v-for="rec in records" :key="rec.id" class="record-card">
        <div class="record-info">
          <span class="record-filename">{{ rec.filename }}</span>
          <span class="record-date">{{ formatDate(rec.created_at) }}</span>
        </div>
        <div class="record-meta">
          <span :class="['status-badge', statusConfig[rec.status]?.class || '']">
            {{ statusConfig[rec.status]?.label || rec.status }}
          </span>
          <span v-if="rec.notes_count > 0" class="record-count">
            {{ rec.notes_count }} note{{ rec.notes_count > 1 ? "s" : "" }}
          </span>
        </div>
        <p v-if="rec.error_message" class="record-error">{{ rec.error_message }}</p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.import-page {
  max-width: var(--content-max);
  margin: 0 auto;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: var(--fs-4xl);
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.02em;
}

.page-desc {
  margin-top: 4px;
  font-size: var(--fs-sm);
  color: var(--text-muted);
}

/* Error */
.error-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 48px 24px;
  text-align: center;
}

.error-text {
  color: var(--error);
  font-size: var(--fs-sm);
  margin-bottom: 12px;
}

.retry-btn {
  padding: 6px 18px;
  background: var(--bg-hover);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  font-size: var(--fs-sm);
  font-family: inherit;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.retry-btn:hover {
  background: var(--bg-active);
  color: var(--text-primary);
}

/* Records */
.records-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.record-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
  padding: 16px 20px;
  background: var(--card-bg);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
}

.record-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.record-filename {
  font-size: var(--fs-base);
  font-weight: 600;
  color: var(--text-primary);
}

.record-date {
  font-size: var(--fs-xs);
  color: var(--text-muted);
}

.record-meta {
  display: flex;
  align-items: center;
  gap: 12px;
}

.status-badge {
  padding: 2px 10px;
  border-radius: var(--radius-full);
  font-size: var(--fs-xs);
  font-weight: 600;
}

.status-pending { background: var(--warning-soft); color: var(--warning); }
.status-processing { background: var(--accent-soft); color: var(--accent); }
.status-completed { background: var(--success-soft); color: var(--success); }
.status-failed { background: var(--error-soft); color: var(--error); }

.record-count {
  font-size: var(--fs-xs);
  color: var(--text-muted);
}

.record-error {
  width: 100%;
  padding: 8px 12px;
  background: var(--error-soft);
  border-radius: var(--radius-xs);
  font-size: var(--fs-xs);
  color: var(--error);
}
</style>
