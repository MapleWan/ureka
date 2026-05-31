import { defineStore } from "pinia";
import { ref, watch } from "vue";
import api from "@/utils/api";
import type { Note } from "@/types";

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

  let autoSaveTimer: ReturnType<typeof setInterval> | null = null;

  // Watch for content changes to mark dirty
  watch([title, content], () => {
    if (noteId.value) {
      isDirty.value =
        content.value !== lastSavedContent.value;
    } else {
      isDirty.value =
        title.value !== "" || content.value !== "";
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
  }

  function resetForNew() {
    noteId.value = null;
    title.value = "";
    content.value = "";
    wordCount.value = 0;
    updatedAt.value = "";
    lastSavedContent.value = "";
    isDirty.value = false;
    // Restore draft from localStorage
    const draft = localStorage.getItem(DRAFT_KEY);
    if (draft) {
      try {
        const parsed = JSON.parse(draft);
        if (parsed.title) title.value = parsed.title;
        if (parsed.content) content.value = parsed.content;
      } catch {
        /* ignore corrupt draft */
      }
    }
  }

  async function save(): Promise<string> {
    isSaving.value = true;
    try {
      let data: Note;
      if (noteId.value) {
        data = await api.put<Note>(`/notes/${noteId.value}`, {
          title: title.value,
          content: content.value,
        });
      } else {
        data = await api.post<Note>("/notes", {
          title: title.value || "Untitled",
          content: content.value,
        });
        noteId.value = data.id;
      }
      lastSavedContent.value = content.value;
      isDirty.value = false;
      localStorage.removeItem(DRAFT_KEY);
      return noteId.value!;
    } finally {
      isSaving.value = false;
    }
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
    loadNote,
    resetForNew,
    save,
    markDirty,
    saveDraftToLocalStorage,
    startAutoSave,
    stopAutoSave,
  };
});
