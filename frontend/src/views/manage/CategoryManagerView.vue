<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useCategoriesStore } from "@/stores/categories";
import { useLanguage } from "@/composables/useLanguage";
import EmptyState from "@/components/common/EmptyState.vue";
import SkeletonCard from "@/components/common/SkeletonCard.vue";

const categoriesStore = useCategoriesStore();
const { t, locale } = useLanguage();

const showCreateModal = ref(false);
const editingCategory = ref<{ id: string; name: string; parent_id: string | null } | null>(null);
const formName = ref("");
const formParentId = ref<string | null>(null);
const formError = ref("");
const deleteConfirmId = ref<string | null>(null);

onMounted(() => {
  categoriesStore.fetchCategories();
});

function openCreate(parentId: string | null = null) {
  formName.value = "";
  formParentId.value = parentId;
  formError.value = "";
  editingCategory.value = null;
  showCreateModal.value = true;
}

function openEdit(cat: any) {
  formName.value = cat.name;
  formParentId.value = cat.parent_id;
  formError.value = "";
  editingCategory.value = cat;
  showCreateModal.value = true;
}

function closeModal() {
  showCreateModal.value = false;
  editingCategory.value = null;
}

async function handleSubmit() {
  formError.value = "";
  if (!formName.value.trim()) {
    formError.value = locale.value === "zh-CN" ? "分类名称不能为空" : "Category name is required";
    return;
  }
  try {
    if (editingCategory.value) {
      await categoriesStore.updateCategory(editingCategory.value.id, {
        name: formName.value.trim(),
        parent_id: formParentId.value,
      });
    } else {
      await categoriesStore.createCategory(formName.value.trim(), formParentId.value);
    }
    closeModal();
  } catch (e: any) {
    formError.value = e.message || (locale.value === "zh-CN" ? "保存分类失败" : "Failed to save category");
  }
}

async function handleDelete() {
  if (deleteConfirmId.value) {
    try {
      await categoriesStore.deleteCategory(deleteConfirmId.value);
      deleteConfirmId.value = null;
    } catch (e: any) {
      formError.value = e.message || "Cannot delete category with children";
    }
  }
}

function getFlatOptions(excludeId?: string): { id: string; label: string }[] {
  const result: { id: string; label: string }[] = [];
  result.push({ id: "", label: "(None — top level)" });
  const walk = (items: any[], depth: number) => {
    for (const item of items) {
      if (item.id !== excludeId) {
        result.push({ id: item.id, label: "— ".repeat(depth + 1) + item.name });
        if (item.children?.length) walk(item.children, depth + 1);
      }
    }
  };
  walk(categoriesStore.categories, 0);
  return result;
}
</script>

<template>
  <div class="max-w-[var(--content-max)] mx-auto p-6">
    <header class="flex items-start justify-between mb-6">
      <div>
        <h1 class="text-4xl font-700 text-text-primary tracking-tight mb-1">{{ t("category.title") }}</h1>
        <p class="text-sm text-text-muted">{{ t("category.manageDesc") }}</p>
      </div>
      <button class="btn-primary" @click="openCreate(null)">+ {{ t("category.newCategory") }}</button>
    </header>

    <SkeletonCard v-if="categoriesStore.loading && categoriesStore.categories.length === 0" :count="3" />

    <EmptyState
      v-else-if="categoriesStore.categories.length === 0"
      icon="📂"
      :title="t('category.noCategories')"
      :description="t('category.noCatDesc')"
      :action-label="t('category.createCategory')"
      @action="openCreate(null)"
    />

    <div v-else class="flex flex-col gap-1">
      <template v-for="cat in categoriesStore.categories" :key="cat.id">
        <div class="flex items-center justify-between px-3.5 py-2.5 bg-bg-card rounded-md border-border-subtle">
          <div class="flex items-center gap-2 flex-1">
            <span class="text-sm font-500 text-text-primary"><span class="text-sm">📁</span> {{ cat.name }}</span>
            <span v-if="cat.children?.length" class="text-xs text-text-muted">
              {{ t("category.subcategoryCount", { n: cat.children.length }) }}
            </span>
          </div>
          <div class="flex gap-1">
            <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" :title="t('category.addSub')" @click="openCreate(cat.id)">➕</button>
            <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" :title="t('common.edit')" @click="openEdit(cat)">✏️</button>
            <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" :title="t('common.delete')" @click="deleteConfirmId = cat.id">🗑️</button>
          </div>
        </div>
        <template v-if="cat.children?.length">
          <div v-for="child in cat.children" :key="child.id" class="flex items-center justify-between px-3.5 py-2.5 bg-bg-hover rounded-md ml-6 border-border-subtle">
            <div class="flex items-center gap-2 flex-1">
              <span class="text-sm font-500 text-text-primary"><span class="text-sm">📂</span> {{ child.name }}</span>
            </div>
            <div class="flex gap-1">
              <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" :title="t('category.addSub')" @click="openCreate(child.id)">➕</button>
              <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" :title="t('common.edit')" @click="openEdit(child)">✏️</button>
              <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" :title="t('common.delete')" @click="deleteConfirmId = child.id">🗑️</button>
            </div>
          </div>
          <template v-for="child in cat.children" :key="'deep-' + child.id">
            <div v-for="grandchild in child.children" :key="grandchild.id" class="flex items-center justify-between px-3.5 py-2.5 bg-bg-hover rounded-md ml-12 opacity-85 border-border-subtle">
              <div class="flex items-center gap-2 flex-1">
                <span class="text-sm font-500 text-text-primary"><span class="text-sm">📄</span> {{ grandchild.name }}</span>
              </div>
              <div class="flex gap-1">
                <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" :title="t('common.edit')" @click="openEdit(grandchild)">✏️</button>
                <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" :title="t('common.delete')" @click="deleteConfirmId = grandchild.id">🗑️</button>
              </div>
            </div>
          </template>
        </template>
      </template>
    </div>

    <!-- Modal: Create/Edit -->
    <div v-if="showCreateModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal-card">
        <h2 class="text-xl font-700 text-text-primary mb-4">{{ editingCategory ? t('category.editCategory') : t('category.newCategory') }}</h2>
        <div class="flex flex-col gap-2 mb-5">
          <label class="text-xs font-600 text-text-secondary mt-1">{{ t("category.name") }}</label>
          <input v-model="formName" class="input-base" :placeholder="t('category.placeholderName')" @keyup.enter="handleSubmit" />
          <label class="text-xs font-600 text-text-secondary mt-1">{{ t("category.parent") }}</label>
          <select v-model="formParentId" class="select-base">
            <option v-for="opt in getFlatOptions(editingCategory?.id)" :key="opt.id" :value="opt.id || null">
              {{ opt.label }}
            </option>
          </select>
          <p v-if="formError" class="text-xs text-error">{{ formError }}</p>
        </div>
        <div class="flex justify-end gap-2">
          <button class="btn-secondary" @click="closeModal">{{ t("common.cancel") }}</button>
          <button class="btn-primary" @click="handleSubmit">{{ editingCategory ? t("common.save") : t("common.create") }}</button>
        </div>
      </div>
    </div>

    <!-- Modal: Delete confirm -->
    <div v-if="deleteConfirmId" class="modal-overlay" @click.self="deleteConfirmId = null">
      <div class="modal-card w-90">
        <h2 class="text-xl font-700 text-text-primary mb-4">Delete Category</h2>
        <p class="text-sm text-text-secondary mb-4 line-height-relaxed">This will remove the category. Notes in this category will become uncategorized. Child categories must be deleted first.</p>
        <div class="flex justify-end gap-2">
          <button class="btn-secondary" @click="deleteConfirmId = null">Cancel</button>
          <button class="bg-error text-white rounded-sm px-4 py-2 font-600 text-sm cursor-pointer border-none hover:brightness-110" @click="handleDelete">Delete</button>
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
  padding: 24px; width: 400px; max-width: 90vw; box-shadow: var(--shadow-xl);
}
</style>
