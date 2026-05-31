import { defineStore } from "pinia";
import { ref } from "vue";
import api from "@/utils/api";
import type { Tag } from "@/types";

export const useTagsStore = defineStore("tags", () => {
  const tags = ref<Tag[]>([]);
  const loading = ref(false);

  async function fetchTags(sort = "created_at") {
    loading.value = true;
    try {
      const data = await api.get<Tag[]>("/tags", { sort });
      tags.value = data;
    } finally {
      loading.value = false;
    }
  }

  async function createTag(
    name: string,
    color: string = "#3B82F6",
    description?: string
  ): Promise<Tag> {
    const data = await api.post<Tag>("/tags", { name, color, description });
    await fetchTags();
    return data;
  }

  async function updateTag(
    id: string,
    updates: Partial<Pick<Tag, "name" | "color" | "description">>
  ): Promise<Tag> {
    const data = await api.put<Tag>(`/tags/${id}`, updates);
    await fetchTags();
    return data;
  }

  async function deleteTag(id: string): Promise<void> {
    await api.delete(`/tags/${id}`);
    await fetchTags();
  }

  return {
    tags,
    loading,
    fetchTags,
    createTag,
    updateTag,
    deleteTag,
  };
});
