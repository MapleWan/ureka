import { defineStore } from "pinia";
import { ref } from "vue";
import api from "@/utils/api";
import type { Note, NoteListResponse } from "@/types";

export const useNotesStore = defineStore("notes", () => {
  const notes = ref<Note[]>([]);
  const total = ref(0);
  const page = ref(1);
  const pageSize = ref(20);
  const sort = ref("-updated_at");
  const pinned = ref<"all" | "pinned" | "unpinned">("all");
  const archived = ref(false);
  const tagId = ref<string | null>(null);
  const categoryId = ref<string | null>(null);
  const loading = ref(false);

  async function fetchNotes() {
    loading.value = true;
    try {
      const params: Record<string, string> = {
        page: String(page.value),
        page_size: String(pageSize.value),
        sort: sort.value,
        archived: String(archived.value),
      };
      if (pinned.value !== "all") {
        params.pinned = pinned.value;
      }
      if (tagId.value) {
        params.tag_id = tagId.value;
      }
      if (categoryId.value) {
        params.category_id = categoryId.value;
      }
      const data = await api.get<NoteListResponse>("/notes", params);
      notes.value = data.items;
      total.value = data.total;
      page.value = data.page;
    } finally {
      loading.value = false;
    }
  }

  function setPage(p: number) {
    page.value = p;
    fetchNotes();
  }

  function setSort(s: string) {
    sort.value = s;
    page.value = 1;
    fetchNotes();
  }

  function setPinnedFilter(p: "all" | "pinned" | "unpinned") {
    pinned.value = p;
    page.value = 1;
    fetchNotes();
  }

  function setTagFilter(tid: string | null) {
    tagId.value = tid;
    page.value = 1;
    fetchNotes();
  }

  function clearTagFilter() {
    tagId.value = null;
    page.value = 1;
    fetchNotes();
  }

  function setCategoryFilter(cid: string | null) {
    categoryId.value = cid;
    page.value = 1;
    fetchNotes();
  }

  function clearCategoryFilter() {
    categoryId.value = null;
    page.value = 1;
    fetchNotes();
  }

  async function deleteNote(id: string): Promise<void> {
    await api.delete(`/notes/${id}`);
    await fetchNotes();
  }

  async function togglePin(id: string): Promise<void> {
    const data = await api.post<Note>(`/notes/${id}/pin`);
    const idx = notes.value.findIndex((n) => n.id === id);
    if (idx !== -1) notes.value[idx] = data;
  }

  async function toggleArchive(id: string): Promise<void> {
    const data = await api.post<Note>(`/notes/${id}/archive`);
    const idx = notes.value.findIndex((n) => n.id === id);
    if (idx !== -1) notes.value[idx] = data;
  }

  return {
    notes,
    total,
    page,
    pageSize,
    sort,
    pinned,
    archived,
    tagId,
    categoryId,
    loading,
    fetchNotes,
    setPage,
    setSort,
    setPinnedFilter,
    setTagFilter,
    clearTagFilter,
    setCategoryFilter,
    clearCategoryFilter,
    deleteNote,
    togglePin,
    toggleArchive,
  };
});
