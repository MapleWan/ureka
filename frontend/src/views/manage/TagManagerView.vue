<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useTagsStore } from "@/stores/tags";
import EmptyState from "@/components/common/EmptyState.vue";
import SkeletonCard from "@/components/common/SkeletonCard.vue";

const tagsStore = useTagsStore();

const showCreateModal = ref(false);
const editingTag = ref<{ id: string; name: string; color: string; description?: string } | null>(null);
const formName = ref("");
const formColor = ref("#3B82F6");
const formDescription = ref("");
const formError = ref("");
const deleteConfirmId = ref<string | null>(null);

const PRESET_COLORS = [
  "#3B82F6", "#EF4444", "#10B981", "#F59E0B", "#8B5CF6",
  "#EC4899", "#06B6D4", "#F97316", "#6366F1", "#14B8A6",
];

onMounted(() => {
  tagsStore.fetchTags();
});

function openCreate() {
  formName.value = "";
  formColor.value = "#3B82F6";
  formDescription.value = "";
  formError.value = "";
  editingTag.value = null;
  showCreateModal.value = true;
}

function openEdit(tag: any) {
  formName.value = tag.name;
  formColor.value = tag.color;
  formDescription.value = tag.description || "";
  formError.value = "";
  editingTag.value = tag;
  showCreateModal.value = true;
}

function closeModal() {
  showCreateModal.value = false;
  editingTag.value = null;
}

async function handleSubmit() {
  formError.value = "";
  if (!formName.value.trim()) {
    formError.value = "Tag name is required";
    return;
  }
  try {
    if (editingTag.value) {
      await tagsStore.updateTag(editingTag.value.id, {
        name: formName.value.trim(),
        color: formColor.value,
        description: formDescription.value || undefined,
      });
    } else {
      await tagsStore.createTag(formName.value.trim(), formColor.value, formDescription.value || undefined);
    }
    closeModal();
  } catch (e: any) {
    formError.value = e.message || "Failed to save tag";
  }
}

async function confirmDelete(id: string) {
  deleteConfirmId.value = id;
}

async function handleDelete() {
  if (deleteConfirmId.value) {
    await tagsStore.deleteTag(deleteConfirmId.value);
    deleteConfirmId.value = null;
  }
}
</script>

<template>
  <div class="tag-manager">
    <header class="page-header">
      <div>
        <h1 class="page-title">Tags</h1>
        <p class="page-subtitle">Manage your tags and their colors</p>
      </div>
      <button class="btn-primary" @click="openCreate">+ New Tag</button>
    </header>

    <SkeletonCard v-if="tagsStore.loading && tagsStore.tags.length === 0" :count="3" />

    <EmptyState
      v-else-if="tagsStore.tags.length === 0"
      icon="🏷️"
      title="No tags yet"
      description="Create tags to organize your notes."
      action-label="Create Tag"
      @action="openCreate"
    />

    <div v-else class="tag-grid">
      <div v-for="tag in tagsStore.tags" :key="tag.id" class="tag-card">
        <div class="tag-card__color" :style="{ background: tag.color }"></div>
        <div class="tag-card__info">
          <span class="tag-card__name">{{ tag.name }}</span>
          <span class="tag-card__count">{{ tag.note_count ?? 0 }} notes</span>
          <span v-if="tag.description" class="tag-card__desc">{{ tag.description }}</span>
        </div>
        <div class="tag-card__actions">
          <button class="btn-icon-sm" title="Edit" @click="openEdit(tag)">✏️</button>
          <button class="btn-icon-sm" title="Delete" @click="confirmDelete(tag.id)">🗑️</button>
        </div>
      </div>
    </div>

    <!-- Create/Edit Modal -->
    <div v-if="showCreateModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal-card">
        <h2 class="modal-title">{{ editingTag ? 'Edit Tag' : 'New Tag' }}</h2>
        <div class="modal-body">
          <label class="form-label">Name</label>
          <input v-model="formName" class="form-input" placeholder="Tag name" @keyup.enter="handleSubmit" />

          <label class="form-label">Color</label>
          <div class="color-grid">
            <button
              v-for="c in PRESET_COLORS"
              :key="c"
              class="color-swatch"
              :class="{ 'color-swatch--active': formColor === c }"
              :style="{ background: c }"
              @click="formColor = c"
            ></button>
          </div>

          <label class="form-label">Description (optional)</label>
          <input v-model="formDescription" class="form-input" placeholder="Short description" />

          <p v-if="formError" class="form-error">{{ formError }}</p>
        </div>
        <div class="modal-actions">
          <button class="btn-secondary" @click="closeModal">Cancel</button>
          <button class="btn-primary" @click="handleSubmit">{{ editingTag ? 'Save' : 'Create' }}</button>
        </div>
      </div>
    </div>

    <!-- Delete confirm modal -->
    <div v-if="deleteConfirmId" class="modal-overlay" @click.self="deleteConfirmId = null">
      <div class="modal-card modal-card--sm">
        <h2 class="modal-title">Delete Tag</h2>
        <p class="modal-text">This will remove the tag from all associated notes. This action cannot be undone.</p>
        <div class="modal-actions">
          <button class="btn-secondary" @click="deleteConfirmId = null">Cancel</button>
          <button class="btn-danger" @click="handleDelete">Delete</button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.tag-manager {
  max-width: var(--content-max);
  margin: 0 auto;
  padding: 24px;
}

.page-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  margin-bottom: 24px;
}

.page-title {
  font-size: var(--fs-4xl);
  font-weight: 700;
  color: var(--text-primary);
  letter-spacing: -0.02em;
  margin-bottom: 4px;
}

.page-subtitle {
  font-size: var(--fs-sm);
  color: var(--text-muted);
}

.btn-primary {
  padding: 8px 16px;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 600;
  font-family: inherit;
  cursor: pointer;
}

.btn-primary:hover { filter: brightness(1.1); }
.btn-secondary {
  padding: 8px 16px;
  background: var(--bg-hover);
  color: var(--text-secondary);
  border: none;
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 500;
  font-family: inherit;
  cursor: pointer;
}

.btn-danger {
  padding: 8px 16px;
  background: #EF4444;
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 600;
  font-family: inherit;
  cursor: pointer;
}

.list-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 64px 24px;
  text-align: center;
  color: var(--text-muted);
}

.list-state__text { font-size: var(--fs-lg); font-weight: 500; color: var(--text-secondary); margin-bottom: 4px; }
.list-state__hint { font-size: var(--fs-sm); }

.tag-grid { display: grid; gap: 10px; }

.tag-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: var(--card-bg);
  border: var(--card-border);
  border-radius: var(--radius-md);
}

.tag-card__color { width: 14px; height: 14px; border-radius: 50%; flex-shrink: 0; }
.tag-card__info { flex: 1; display: flex; flex-direction: column; }
.tag-card__name { font-size: var(--fs-sm); font-weight: 600; color: var(--text-primary); }
.tag-card__count { font-size: var(--fs-xs); color: var(--text-muted); }
.tag-card__desc { font-size: var(--fs-xs); color: var(--text-muted); margin-top: 2px; }

.tag-card__actions { display: flex; gap: 4px; }
.btn-icon-sm {
  background: none; border: none; cursor: pointer;
  font-size: 14px; padding: 4px; border-radius: var(--radius-xs);
  transition: background var(--transition-fast);
}
.btn-icon-sm:hover { background: var(--bg-hover); }

.modal-overlay {
  position: fixed; inset: 0; background: rgba(0,0,0,0.4);
  display: flex; align-items: center; justify-content: center; z-index: 200;
}

.modal-card {
  background: var(--card-bg); border-radius: var(--radius-lg);
  padding: 24px; width: 380px; max-width: 90vw; box-shadow: var(--shadow-xl);
}
.modal-card--sm { width: 360px; }

.modal-title { font-size: var(--fs-xl); font-weight: 700; color: var(--text-primary); margin-bottom: 16px; }
.modal-body { display: flex; flex-direction: column; gap: 8px; margin-bottom: 20px; }
.modal-text { font-size: var(--fs-sm); color: var(--text-secondary); margin-bottom: 16px; line-height: var(--lh-relaxed); }
.form-label { font-size: var(--fs-xs); font-weight: 600; color: var(--text-secondary); margin-top: 4px; }

.form-input {
  padding: 8px 10px; background: var(--input-bg); border: 1px solid var(--input-border);
  border-radius: var(--radius-sm); color: var(--text-primary); font-size: var(--fs-sm);
  font-family: inherit; outline: none;
}
.form-input:focus { border-color: var(--accent); }
.form-error { font-size: var(--fs-xs); color: #EF4444; }

.color-grid { display: flex; gap: 6px; flex-wrap: wrap; }
.color-swatch {
  width: 28px; height: 28px; border-radius: 50%; border: 2px solid transparent;
  cursor: pointer; transition: border-color var(--transition-fast);
}
.color-swatch--active {
  border-color: var(--text-primary);
  box-shadow: 0 0 0 2px var(--card-bg), 0 0 0 4px currentColor;
}

.modal-actions { display: flex; justify-content: flex-end; gap: 8px; }
</style>
