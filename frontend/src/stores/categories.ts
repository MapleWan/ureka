import { defineStore } from "pinia";
import { ref } from "vue";
import api from "@/utils/api";
import type { Category } from "@/types";

export const useCategoriesStore = defineStore("categories", () => {
  const categories = ref<Category[]>([]);
  const loading = ref(false);

  async function fetchCategories() {
    loading.value = true;
    try {
      const data = await api.get<Category[]>("/categories");
      categories.value = data;
    } finally {
      loading.value = false;
    }
  }

  async function createCategory(
    name: string,
    parentId?: string | null,
    sortOrder: number = 0
  ): Promise<Category> {
    const data = await api.post<Category>("/categories", {
      name,
      parent_id: parentId || null,
      sort_order: sortOrder,
    });
    await fetchCategories();
    return data;
  }

  async function updateCategory(
    id: string,
    updates: Partial<Pick<Category, "name" | "parent_id" | "sort_order">>
  ): Promise<Category> {
    const data = await api.put<Category>(`/categories/${id}`, updates);
    await fetchCategories();
    return data;
  }

  async function deleteCategory(id: string): Promise<void> {
    await api.delete(`/categories/${id}`);
    await fetchCategories();
  }

  return {
    categories,
    loading,
    fetchCategories,
    createCategory,
    updateCategory,
    deleteCategory,
  };
});
