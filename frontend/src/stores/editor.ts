import { defineStore } from "pinia";
import { ref, watch } from "vue";
import api from "@/utils/api";
import type { Note } from "@/types";
import { useToast } from "@/composables/useToast";
import { useAttachmentsStore } from "./attachments";

const DRAFT_KEY = "ureka_draft";

function formatRelativeDate(iso: string): string {
  const d = new Date(iso);
  const now = new Date();
  const diff = now.getTime() - d.getTime();
  const days = Math.floor(diff / 86400000);
  if (days === 0) return "today";
  if (days === 1) return "yesterday";
  if (days < 7) return `${days} days ago`;
  return d.toLocaleDateString("zh-CN", { month: "short", day: "numeric" });
}

export const useEditorStore = defineStore("editor", () => {
  const noteId = ref<string | null>(null);
  const title = ref("");
  const content = ref("");
  const wordCount = ref(0);
  const updatedAt = ref("");
  const isDirty = ref(false);
  const isSaving = ref(false);
  const lastSavedContent = ref("");
  const selectedTags = ref<Array<{ id: string; name: string; color: string }>>([]);
  const selectedCategoryId = ref<string | null>(null);
  const isPinned = ref(false);
  const isIndexed = ref(true);
  const indexingStatus = ref("pending");
  const indexingError = ref<string | null>(null);

  let autoSaveTimer: ReturnType<typeof setInterval> | null = null;

  // Watch for content changes to mark dirty
  watch([title, content, selectedTags, selectedCategoryId], () => {
    if (noteId.value) {
      isDirty.value =
        content.value !== lastSavedContent.value ||
        selectedTags.value.length > 0 ||
        selectedCategoryId.value !== null;
    } else {
      isDirty.value =
        title.value !== "" || content.value !== "" ||
        selectedTags.value.length > 0 || selectedCategoryId.value !== null;
    }
  });

  async function loadNote(id: string) {
    const data = await api.get<Note>(`/notes/${id}`);
    noteId.value = data.id;
    title.value = data.title;
    content.value = data.content;
    wordCount.value = data.word_count;
    updatedAt.value = formatRelativeDate(data.updated_at);
    lastSavedContent.value = data.content;
    isDirty.value = false;
    selectedTags.value = (data.tags || []).map((t: any) => ({
      id: t.id,
      name: t.name,
      color: t.color,
    }));
    selectedCategoryId.value = (data as any).category?.id || null;
    isPinned.value = data.is_pinned ?? false;
    isIndexed.value = data.is_indexed ?? true;
    indexingStatus.value = data.indexing_status || "pending";
    indexingError.value = data.indexing_error || null;

    // 加载笔记关联的附件
    const attachmentsStore = useAttachmentsStore();
    attachmentsStore.fetchAttachments(data.id);
  }

  function resetForNew() {
    noteId.value = null;
    title.value = "";
    content.value = "";
    wordCount.value = 0;
    updatedAt.value = "";
    lastSavedContent.value = "";
    isDirty.value = false;
    selectedTags.value = [];
    selectedCategoryId.value = null;
    isPinned.value = false;
    isIndexed.value = true;
    indexingStatus.value = "pending";
    indexingError.value = null;
    // 新建笔记时清除旧草稿，避免上一份未保存内容污染新笔记
    localStorage.removeItem(DRAFT_KEY);
  }

  async function save(): Promise<string> {
    isSaving.value = true;
    try {
      const payload: any = {
        title: title.value,
        content: content.value,
        tag_ids: selectedTags.value.map((t) => t.id),
        category_id: selectedCategoryId.value,
        is_indexed: isIndexed.value,
      };
      let data: Note;
      if (noteId.value) {
        data = await api.put<Note>(`/notes/${noteId.value}`, payload);
      } else {
        data = await api.post<Note>("/notes", payload);
        noteId.value = data.id;
      }
      lastSavedContent.value = content.value;
      isDirty.value = false;
      indexingStatus.value = data.indexing_status || "pending";
      indexingError.value = data.indexing_error || null;
      localStorage.removeItem(DRAFT_KEY);

      // 索引失败时弹出错误提示
      if (data.indexing_status === "failed") {
        const toast = useToast();
        const errMsg = data.indexing_error || "索引生成失败";
        toast.error(`🧬 索引失败：${errMsg}`);
      }

      return noteId.value!;
    } finally {
      isSaving.value = false;
    }
  }

  function addTag(tag: { id: string; name: string; color: string }) {
    if (!selectedTags.value.find((t) => t.id === tag.id)) {
      selectedTags.value.push(tag);
    }
  }

  function removeTag(tagId: string) {
    selectedTags.value = selectedTags.value.filter((t) => t.id !== tagId);
  }

  function setCategory(categoryId: string | null) {
    selectedCategoryId.value = categoryId;
  }

  function toggleIndexed() {
    isIndexed.value = !isIndexed.value;
    isDirty.value = true;
  }

  async function togglePin() {
    if (!noteId.value) return;
    const data = await api.post<Note>(`/notes/${noteId.value}/pin`);
    isPinned.value = data.is_pinned;
  }

  function saveDraftToLocalStorage() {
    if (isDirty.value) {
      localStorage.setItem(
        DRAFT_KEY,
        JSON.stringify({
          title: title.value,
          content: content.value,
        })
      );
    }
  }

  function startAutoSave() {
    stopAutoSave();
    autoSaveTimer = setInterval(() => {
      saveDraftToLocalStorage();
    }, 30000); // every 30s
  }

  function stopAutoSave() {
    if (autoSaveTimer) {
      clearInterval(autoSaveTimer);
      autoSaveTimer = null;
    }
  }

  function markDirty() {
    isDirty.value = true;
  }

  return {
    noteId,
    title,
    content,
    wordCount,
    updatedAt,
    isDirty,
    isSaving,
    selectedTags,
    selectedCategoryId,
    isIndexed,
    indexingStatus,
    indexingError,
    loadNote,
    resetForNew,
    save,
    markDirty,
    saveDraftToLocalStorage,
    startAutoSave,
    stopAutoSave,
    addTag,
    removeTag,
    setCategory,
    toggleIndexed,
    isPinned,
    togglePin,
  };
});
