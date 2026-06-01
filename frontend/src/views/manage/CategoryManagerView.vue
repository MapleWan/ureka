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
  <div class="cat-manager">
    <header class="page-header">
      <div>
        <h1 class="page-title">Categories</h1>
        <p class="page-subtitle">Organize notes with hierarchical categories</p>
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

    <div v-else class="cat-tree">
      <template v-for="cat in categoriesStore.categories" :key="cat.id">
        <div class="cat-tree-row">
          <div class="cat-tree-row__main">
            <span class="cat-tree-row__name">
              <span class="cat-folder-icon">📁</span> {{ cat.name }}
            </span>
            <span v-if="cat.children?.length" class="cat-tree-row__count">
              {{ cat.children.length }} subcategories
            </span>
          </div>
          <div class="cat-tree-row__actions">
            <button class="btn-icon-sm" title="Add subcategory" @click="openCreate(cat.id)">➕</button>
            <button class="btn-icon-sm" title="Edit" @click="openEdit(cat)">✏️</button>
            <button class="btn-icon-sm" title="Delete" @click="deleteConfirmId = cat.id">🗑️</button>
          </div>
        </div>
        <template v-if="cat.children?.length">
          <div v-for="child in cat.children" :key="child.id" class="cat-tree-row cat-tree-row--child">
            <div class="cat-tree-row__main">
              <span class="cat-tree-row__name"><span class="cat-folder-icon">📂</span> {{ child.name }}</span>
            </div>
            <div class="cat-tree-row__actions">
              <button class="btn-icon-sm" title="Add subcategory" @click="openCreate(child.id)">➕</button>
              <button class="btn-icon-sm" title="Edit" @click="openEdit(child)">✏️</button>
              <button class="btn-icon-sm" title="Delete" @click="deleteConfirmId = child.id">🗑️</button>
            </div>
          </div>
          <template v-for="child in cat.children" :key="'deep-' + child.id">
            <div v-for="grandchild in child.children" :key="grandchild.id" class="cat-tree-row cat-tree-row--grandchild">
              <div class="cat-tree-row__main">
                <span class="cat-tree-row__name"><span class="cat-folder-icon">📄</span> {{ grandchild.name }}</span>
              </div>
              <div class="cat-tree-row__actions">
                <button class="btn-icon-sm" title="Edit" @click="openEdit(grandchild)">✏️</button>
                <button class="btn-icon-sm" title="Delete" @click="deleteConfirmId = grandchild.id">🗑️</button>
              </div>
            </div>
          </template>
        </template>
      </template>
    </div>

    <!-- Modal: Create/Edit -->
    <div v-if="showCreateModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal-card">
        <h2 class="modal-title">{{ editingCategory ? 'Edit Category' : 'New Category' }}</h2>
        <div class="modal-body">
          <label class="form-label">Name</label>
          <input v-model="formName" class="form-input" placeholder="Category name" @keyup.enter="handleSubmit" />
          <label class="form-label">Parent Category</label>
          <select v-model="formParentId" class="form-select">
            <option v-for="opt in getFlatOptions(editingCategory?.id)" :key="opt.id" :value="opt.id || null">
              {{ opt.label }}
            </option>
          </select>
          <p v-if="formError" class="form-error">{{ formError }}</p>
        </div>
        <div class="modal-actions">
          <button class="btn-secondary" @click="closeModal">Cancel</button>
          <button class="btn-primary" @click="handleSubmit">{{ editingCategory ? 'Save' : 'Create' }}</button>
        </div>
      </div>
    </div>

    <!-- Modal: Delete confirm -->
    <div v-if="deleteConfirmId" class="modal-overlay" @click.self="deleteConfirmId = null">
      <div class="modal-card modal-card--sm">
        <h2 class="modal-title">Delete Category</h2>
        <p class="modal-text">This will remove the category. Notes in this category will become uncategorized. Child categories must be deleted first.</p>
        <div class="modal-actions">
          <button class="btn-secondary" @click="deleteConfirmId = null">Cancel</button>
          <button class="btn-danger" @click="handleDelete">Delete</button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.cat-manager {
  max-width: var(--content-max);
  margin: 0 auto;
  padding: 24px;
}

.page-header { display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 24px; }
.page-title { font-size: var(--fs-4xl); font-weight: 700; color: var(--text-primary); letter-spacing: -0.02em; margin-bottom: 4px; }
.page-subtitle { font-size: var(--fs-sm); color: var(--text-muted); }

.btn-primary { padding: 8px 16px; background: var(--accent); color: #fff; border: none; border-radius: var(--radius-sm); font-size: var(--fs-sm); font-weight: 600; font-family: inherit; cursor: pointer; }
.btn-primary:hover { filter: brightness(1.1); }
.btn-secondary { padding: 8px 16px; background: var(--bg-hover); color: var(--text-secondary); border: none; border-radius: var(--radius-sm); font-size: var(--fs-sm); font-weight: 500; font-family: inherit; cursor: pointer; }
.btn-danger { padding: 8px 16px; background: #EF4444; color: #fff; border: none; border-radius: var(--radius-sm); font-size: var(--fs-sm); font-weight: 600; font-family: inherit; cursor: pointer; }

.list-state { display: flex; flex-direction: column; align-items: center; padding: 64px 24px; text-align: center; color: var(--text-muted); }
.list-state__text { font-size: var(--fs-lg); font-weight: 500; color: var(--text-secondary); margin-bottom: 4px; }
.list-state__hint { font-size: var(--fs-sm); }

.cat-tree { display: flex; flex-direction: column; gap: 4px; }
.cat-tree-row { display: flex; align-items: center; justify-content: space-between; padding: 10px 14px; background: var(--card-bg); border: var(--card-border); border-radius: var(--radius-md); }
.cat-tree-row--child { margin-left: 24px; background: var(--bg-hover); }
.cat-tree-row--grandchild { margin-left: 48px; background: var(--bg-hover); opacity: 0.85; }
.cat-tree-row__main { display: flex; align-items: center; gap: 8px; flex: 1; }
.cat-tree-row__name { font-size: var(--fs-sm); font-weight: 500; color: var(--text-primary); }
.cat-folder-icon { font-size: 14px; }
.cat-tree-row__count { font-size: var(--fs-xs); color: var(--text-muted); }
.cat-tree-row__actions { display: flex; gap: 4px; }
.btn-icon-sm { background: none; border: none; cursor: pointer; font-size: 14px; padding: 4px; border-radius: var(--radius-xs); transition: background var(--transition-fast); }
.btn-icon-sm:hover { background: var(--bg-active); }

.modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.4); display: flex; align-items: center; justify-content: center; z-index: 200; }
.modal-card { background: var(--card-bg); border-radius: var(--radius-lg); padding: 24px; width: 400px; max-width: 90vw; box-shadow: var(--shadow-xl); }
.modal-card--sm { width: 360px; }
.modal-title { font-size: var(--fs-xl); font-weight: 700; color: var(--text-primary); margin-bottom: 16px; }
.modal-body { display: flex; flex-direction: column; gap: 8px; margin-bottom: 20px; }
.modal-text { font-size: var(--fs-sm); color: var(--text-secondary); margin-bottom: 16px; line-height: var(--lh-relaxed); }
.form-label { font-size: var(--fs-xs); font-weight: 600; color: var(--text-secondary); margin-top: 4px; }
.form-input, .form-select { padding: 8px 10px; background: var(--input-bg); border: 1px solid var(--input-border); border-radius: var(--radius-sm); color: var(--text-primary); font-size: var(--fs-sm); font-family: inherit; outline: none; }
.form-input:focus, .form-select:focus { border-color: var(--accent); }
.form-error { font-size: var(--fs-xs); color: #EF4444; }
.modal-actions { display: flex; justify-content: flex-end; gap: 8px; }
</style>
