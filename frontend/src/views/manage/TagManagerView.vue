<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useTagsStore } from "@/stores/tags";
import { useLanguage } from "@/composables/useLanguage";
import EmptyState from "@/components/common/EmptyState.vue";
import SkeletonCard from "@/components/common/SkeletonCard.vue";

const tagsStore = useTagsStore();
const { t, locale } = useLanguage();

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
    formError.value = locale.value === "zh-CN" ? "标签名称不能为空" : "Tag name is required";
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
    formError.value = e.message || (locale.value === "zh-CN" ? "保存标签失败" : "Failed to save tag");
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
  <div class="max-w-[var(--content-max)] mx-auto p-6">
    <header class="flex items-start justify-between mb-6">
      <div>
        <h1 class="text-4xl font-700 text-text-primary tracking-tight mb-1">{{ t("tag.title") }}</h1>
        <p class="text-sm text-text-muted">{{ t("tag.manageDesc") }}</p>
      </div>
      <button class="btn-primary" @click="openCreate">+ {{ t("tag.newTag") }}</button>
    </header>

    <SkeletonCard v-if="tagsStore.loading && tagsStore.tags.length === 0" :count="3" />

    <EmptyState
      v-else-if="tagsStore.tags.length === 0"
      icon="🏷️"
      :title="t('tag.noTags')"
      :description="t('tag.noTagsDesc')"
      :action-label="t('tag.createTag')"
      @action="openCreate"
    />

    <div v-else class="flex flex-col gap-2.5">
      <div v-for="tag in tagsStore.tags" :key="tag.id" class="flex items-center gap-3 px-4 py-3 bg-bg-card rounded-md border-border-subtle">
        <div class="w-3.5 h-3.5 rounded-full flex-shrink-0" :style="{ background: tag.color }"></div>
        <div class="flex-1 flex flex-col">
          <span class="text-sm font-600 text-text-primary">{{ tag.name }}</span>
          <span class="text-xs text-text-muted">{{ t("tag.noteCount", { n: tag.note_count ?? 0 }) }}</span>
          <span v-if="tag.description" class="text-xs text-text-muted mt-0.5">{{ tag.description }}</span>
        </div>
        <div class="flex gap-1">
          <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-hover transition-fast" :title="t('common.edit')" @click="openEdit(tag)">✏️</button>
          <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-hover transition-fast" :title="t('common.delete')" @click="confirmDelete(tag.id)">🗑️</button>
        </div>
      </div>
    </div>

    <!-- Create/Edit Modal -->
    <div v-if="showCreateModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal-card">
        <h2 class="text-xl font-700 text-text-primary mb-4">{{ editingTag ? t('tag.editTag') : t('tag.newTag') }}</h2>
        <div class="flex flex-col gap-2 mb-5">
          <label class="text-xs font-600 text-text-secondary mt-1">{{ t("tag.name") }}</label>
          <input v-model="formName" class="input-base" :placeholder="t('tag.placeholderName')" @keyup.enter="handleSubmit" />

          <label class="text-xs font-600 text-text-secondary mt-1">{{ t("tag.color") }}</label>
          <div class="flex gap-1.5 flex-wrap">
            <button
              v-for="c in PRESET_COLORS"
              :key="c"
              class="w-7 h-7 rounded-full border-2 border-transparent cursor-pointer transition-fast"
              :class="{ 'border-text-primary shadow-[0_0_0_2px_var(--card-bg),0_0_0_4px_currentColor]': formColor === c }"
              :style="{ background: c }"
              @click="formColor = c"
            ></button>
          </div>

          <label class="text-xs font-600 text-text-secondary mt-1">{{ t("tag.description") }} ({{ t("tag.optional") }})</label>
          <input v-model="formDescription" class="input-base" :placeholder="t('tag.placeholderDesc')" />

          <p v-if="formError" class="text-xs text-error">{{ formError }}</p>
        </div>
        <div class="flex justify-end gap-2">
          <button class="btn-secondary" @click="closeModal">{{ t("common.cancel") }}</button>
          <button class="btn-primary" @click="handleSubmit">{{ editingTag ? t("common.save") : t("common.create") }}</button>
        </div>
      </div>
    </div>

    <!-- Delete confirm modal -->
    <div v-if="deleteConfirmId" class="modal-overlay" @click.self="deleteConfirmId = null">
      <div class="modal-card w-90">
        <h2 class="text-xl font-700 text-text-primary mb-4">{{ t("tag.deleteTag") }}</h2>
        <p class="text-sm text-text-secondary mb-4 line-height-relaxed">{{ t("tag.deleteConfirm") }}</p>
        <div class="flex justify-end gap-2">
          <button class="btn-secondary" @click="deleteConfirmId = null">{{ t("common.cancel") }}</button>
          <button class="bg-error text-white rounded-sm px-4 py-2 font-600 text-sm cursor-pointer border-none hover:brightness-110" @click="handleDelete">{{ t("common.delete") }}</button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.modal-overlay {
  position: fixed; inset: 0; background: rgba(0,0,0,0.4);
  display: flex; align-items: center; justify-content: center; z-index: 200;
}

.modal-card {
  background: var(--card-bg); border-radius: var(--radius-lg);
  padding: 24px; width: 380px; max-width: 90vw; box-shadow: var(--shadow-xl);
}
</style>
