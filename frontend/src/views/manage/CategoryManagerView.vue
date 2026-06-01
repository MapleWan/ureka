<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useCategoriesStore } from "@/stores/categories";
import EmptyState from "@/components/common/EmptyState.vue";
import SkeletonCard from "@/components/common/SkeletonCard.vue";

const categoriesStore = useCategoriesStore();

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
    formError.value = "Category name is required";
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
    formError.value = e.message || "Failed to save category";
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
        <h1 class="text-4xl font-700 text-text-primary tracking-tight mb-1">Categories</h1>
        <p class="text-sm text-text-muted">Organize notes with hierarchical categories</p>
      </div>
      <button class="btn-primary" @click="openCreate(null)">+ New Category</button>
    </header>

    <SkeletonCard v-if="categoriesStore.loading && categoriesStore.categories.length === 0" :count="3" />

    <EmptyState
      v-else-if="categoriesStore.categories.length === 0"
      icon="📂"
      title="No categories yet"
      description="Create categories to organize your notes into a tree structure."
      action-label="Create Category"
      @action="openCreate(null)"
    />

    <div v-else class="flex flex-col gap-1">
      <template v-for="cat in categoriesStore.categories" :key="cat.id">
        <div class="flex items-center justify-between px-3.5 py-2.5 bg-bg-card rounded-md border-border-subtle">
          <div class="flex items-center gap-2 flex-1">
            <span class="text-sm font-500 text-text-primary"><span class="text-sm">📁</span> {{ cat.name }}</span>
            <span v-if="cat.children?.length" class="text-xs text-text-muted">
              {{ cat.children.length }} subcategories
            </span>
          </div>
          <div class="flex gap-1">
            <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" title="Add subcategory" @click="openCreate(cat.id)">➕</button>
            <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" title="Edit" @click="openEdit(cat)">✏️</button>
            <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" title="Delete" @click="deleteConfirmId = cat.id">🗑️</button>
          </div>
        </div>
        <template v-if="cat.children?.length">
          <div v-for="child in cat.children" :key="child.id" class="flex items-center justify-between px-3.5 py-2.5 bg-bg-hover rounded-md ml-6 border-border-subtle">
            <div class="flex items-center gap-2 flex-1">
              <span class="text-sm font-500 text-text-primary"><span class="text-sm">📂</span> {{ child.name }}</span>
            </div>
            <div class="flex gap-1">
              <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" title="Add subcategory" @click="openCreate(child.id)">➕</button>
              <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" title="Edit" @click="openEdit(child)">✏️</button>
              <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" title="Delete" @click="deleteConfirmId = child.id">🗑️</button>
            </div>
          </div>
          <template v-for="child in cat.children" :key="'deep-' + child.id">
            <div v-for="grandchild in child.children" :key="grandchild.id" class="flex items-center justify-between px-3.5 py-2.5 bg-bg-hover rounded-md ml-12 opacity-85 border-border-subtle">
              <div class="flex items-center gap-2 flex-1">
                <span class="text-sm font-500 text-text-primary"><span class="text-sm">📄</span> {{ grandchild.name }}</span>
              </div>
              <div class="flex gap-1">
                <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" title="Edit" @click="openEdit(grandchild)">✏️</button>
                <button class="bg-transparent border-none cursor-pointer text-sm p-1 rounded-xs hover:bg-bg-active transition-fast" title="Delete" @click="deleteConfirmId = grandchild.id">🗑️</button>
              </div>
            </div>
          </template>
        </template>
      </template>
    </div>

    <!-- Modal: Create/Edit -->
    <div v-if="showCreateModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal-card">
        <h2 class="text-xl font-700 text-text-primary mb-4">{{ editingCategory ? 'Edit Category' : 'New Category' }}</h2>
        <div class="flex flex-col gap-2 mb-5">
          <label class="text-xs font-600 text-text-secondary mt-1">Name</label>
          <input v-model="formName" class="input-base" placeholder="Category name" @keyup.enter="handleSubmit" />
          <label class="text-xs font-600 text-text-secondary mt-1">Parent Category</label>
          <select v-model="formParentId" class="select-base">
            <option v-for="opt in getFlatOptions(editingCategory?.id)" :key="opt.id" :value="opt.id || null">
              {{ opt.label }}
            </option>
          </select>
          <p v-if="formError" class="text-xs text-error">{{ formError }}</p>
        </div>
        <div class="flex justify-end gap-2">
          <button class="btn-secondary" @click="closeModal">Cancel</button>
          <button class="btn-primary" @click="handleSubmit">{{ editingCategory ? 'Save' : 'Create' }}</button>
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
