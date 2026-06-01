<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useEditorStore } from "@/stores/editor";
import { useAttachmentsStore } from "@/stores/attachments";
import MarkdownPreview from "@/components/note/MarkdownPreview.vue";
import TagSelector from "@/components/common/TagSelector.vue";
import CategorySelector from "@/components/common/CategorySelector.vue";
import AttachmentList from "@/components/note/AttachmentList.vue";

const route = useRoute();
const router = useRouter();
const editor = useEditorStore();
const attachmentsStore = useAttachmentsStore();

const showSidePanel = ref(true);

const isNewNote = computed(() => route.params.id === "new");
// Default: new note → edit mode; existing note → preview (read) mode
const isPreview = ref(!isNewNote.value);
const isFullscreen = ref(false);
const error = ref("");

// ── Lifecycle ──────────────────────────────────────────────────────

onMounted(async () => {
  if (isNewNote.value) {
    editor.resetForNew();
  } else {
    try {
      await editor.loadNote(route.params.id as string);
      isPreview.value = true; // existing notes: start in read mode
    } catch {
      error.value = "Note not found or you don't have access.";
    }
  }
  editor.startAutoSave();
  window.addEventListener("keydown", onKeydown);
  window.addEventListener("beforeunload", onBeforeUnload);
});

onUnmounted(() => {
  editor.stopAutoSave();
  window.removeEventListener("keydown", onKeydown);
  window.removeEventListener("beforeunload", onBeforeUnload);
  document.body.style.overflow = "";
});

// Reload when navigating to a different note
watch(
  () => route.params.id,
  async (newId) => {
    if (newId && newId !== "new") {
      await editor.loadNote(newId as string);
      isPreview.value = true; // read mode for existing notes
      error.value = "";
    } else if (newId === "new") {
      editor.resetForNew();
      isPreview.value = false; // edit mode for new notes
      error.value = "";
    }
  }
);

// ── Keyboard shortcuts ────────────────────────────────────────────

function onKeydown(e: KeyboardEvent) {
  if ((e.metaKey || e.ctrlKey) && e.key === "s") {
    e.preventDefault();
    handleSave();
  }
  if (e.key === "Escape" && isFullscreen.value) {
    isFullscreen.value = false;
  }
}

function toggleFullscreen() {
  isFullscreen.value = !isFullscreen.value;
}

// Lock body scroll when fullscreen
watch(isFullscreen, (val) => {
  document.body.style.overflow = val ? "hidden" : "";
});

// ── Before unload ─────────────────────────────────────────────────

function onBeforeUnload(e: BeforeUnloadEvent) {
  if (editor.isDirty) {
    e.preventDefault();
    e.returnValue = "";
  }
}

// ── Drag & Drop 上传 ──────────────────────────────────────────────

const isDragging = ref(false);

function onDragOver(e: DragEvent) {
  e.preventDefault();
  if (e.dataTransfer) {
    e.dataTransfer.dropEffect = "copy";
  }
  isDragging.value = true;
}

function onDragLeave() {
  isDragging.value = false;
}

async function onDrop(e: DragEvent) {
  e.preventDefault();
  isDragging.value = false;

  if (!e.dataTransfer?.files.length) return;
  const files = Array.from(e.dataTransfer.files);

  for (const file of files) {
    if (!isNewNote.value && editor.noteId) {
      await handleFileUpload(file, editor.noteId);
    } else if (isNewNote.value) {
      // 新笔记先保存再上传
      try {
        const savedId = await editor.save();
        router.replace(`/notes/${savedId}`);
        await handleFileUpload(file, savedId);
      } catch {
        // 保存失败则跳过上传
      }
    }
  }
}

// ── Paste 上传 ──────────────────────────────────────────────────────

async function onPaste(e: ClipboardEvent) {
  if (!e.clipboardData?.files.length) return;
  const file = e.clipboardData.files[0];

  // 仅处理图片粘贴
  if (!file.type.startsWith("image/")) return;

  e.preventDefault();

  if (!isNewNote.value && editor.noteId) {
    const attachment = await attachmentsStore.uploadFile(file, editor.noteId);
    if (attachment) {
      insertAttachmentMarkdown(attachment);
    }
  } else if (isNewNote.value) {
    try {
      const savedId = await editor.save();
      router.replace(`/notes/${savedId}`);
      const attachment = await attachmentsStore.uploadFile(file, savedId);
      if (attachment) {
        insertAttachmentMarkdown(attachment);
      }
    } catch {
      // 保存失败
    }
  }
}

async function handleFileUpload(file: File, noteId: string) {
  if (file.type.startsWith("image/")) {
    const attachment = await attachmentsStore.uploadFile(file, noteId);
    if (attachment) {
      insertAttachmentMarkdown(attachment);
    }
  } else {
    await attachmentsStore.uploadFile(file, noteId);
  }
}

function insertAttachmentMarkdown(attachment: { original_name: string; id: string }) {
  const textarea = document.querySelector(".editor-textarea") as HTMLTextAreaElement;
  if (!textarea) return;

  const url = attachmentsStore.getDownloadUrl(attachment.id);
  const md = `![${attachment.original_name}](${url})\n`;
  const start = textarea.selectionStart;
  textarea.setRangeText(md, start, start, "end");
  textarea.dispatchEvent(new Event("input", { bubbles: true }));
  editor.markDirty();
}

// ── Actions ────────────────────────────────────────────────────────

async function handleSave() {
  error.value = "";
  try {
    const savedId = await editor.save();
    if (isNewNote.value) {
      router.replace(`/notes/${savedId}`);
    }
    isPreview.value = true; // back to read mode after save
  } catch (e: any) {
    error.value = e.message || "Failed to save";
  }
}

function enterEditMode() {
  isPreview.value = false;
}

function goBack() {
  router.push("/notes");
}

function onContentInput(e: Event) {
  const target = e.target as HTMLTextAreaElement;
  editor.content = target.value;
  editor.markDirty();
}

// ── Toolbar buttons ──────────────────────────────────────────────

interface ToolbarBtn {
  label: string;
  syntax: string;
  title: string;
}

const toolbarButtons: ToolbarBtn[] = [
  { label: "B", syntax: "bold", title: "Bold" },
  { label: "I", syntax: "italic", title: "Italic" },
  { label: "H1", syntax: "h1", title: "Heading 1" },
  { label: "H2", syntax: "h2", title: "Heading 2" },
  { label: "H3", syntax: "h3", title: "Heading 3" },
  { label: "{ }", syntax: "code", title: "Code block" },
  { label: '"', syntax: "quote", title: "Quote" },
  { label: "•", syntax: "list", title: "Bullet list" },
];

function insertMarkdown(syntax: string) {
  const textarea = document.querySelector(".editor-textarea") as HTMLTextAreaElement;
  if (!textarea) return;

  textarea.focus();

  const start = textarea.selectionStart;
  const end = textarea.selectionEnd;
  const selected = textarea.value.substring(start, end);

  let replacement = "";
  switch (syntax) {
    case "bold":
      replacement = `**${selected || "bold"}**`;
      break;
    case "italic":
      replacement = `*${selected || "italic"}*`;
      break;
    case "h1":
      replacement = `# ${selected || "Heading 1"}`;
      break;
    case "h2":
      replacement = `## ${selected || "Heading 2"}`;
      break;
    case "h3":
      replacement = `### ${selected || "Heading 3"}`;
      break;
    case "code":
      replacement = "```\n" + (selected || "code") + "\n```";
      break;
    case "quote":
      replacement = `> ${selected || "quote"}`;
      break;
    case "list":
      replacement = `- ${selected || "item"}`;
      break;
    case "link":
      replacement = `[${selected || "link"}](url)`;
      break;
  }

  // Use setRangeText to preserve browser native undo stack
  textarea.setRangeText(replacement, start, end, "end");
  // Dispatch input event so Vue updates the bound value
  textarea.dispatchEvent(new Event("input", { bubbles: true }));
}
</script>

<template>
  <div class="editor-page" :class="{ 'editor-page--fullscreen': isFullscreen }">
    <!-- Error state -->
    <div v-if="error" class="editor-error">
      <p>{{ error }}</p>
      <button class="btn-back" @click="goBack">← Back to notes</button>
    </div>

    <template v-else>
      <!-- Top bar -->
      <header class="editor-topbar">
        <!-- Side panel toggle -->
        <button
          class="btn-icon"
          :title="showSidePanel ? 'Hide panel' : 'Show panel'"
          @click="showSidePanel = !showSidePanel"
        >
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
          >
            <rect x="3" y="3" width="18" height="18" rx="2" ry="2" />
            <line x1="15" y1="3" x2="15" y2="21" />
          </svg>
        </button>
        <button class="btn-back" @click="goBack">
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
          >
            <path d="m15 18-6-6 6-6" />
          </svg>
          Notes
        </button>

        <div class="editor-actions">
          <!-- Fullscreen toggle (always visible) -->
          <button
            class="btn-icon"
            :title="isFullscreen ? 'Exit fullscreen' : 'Fullscreen'"
            @click="toggleFullscreen"
          >
            <!-- Expand icon -->
            <svg
              v-if="!isFullscreen"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <polyline points="15 3 21 3 21 9" />
              <polyline points="9 21 3 21 3 15" />
              <line x1="21" y1="3" x2="14" y2="10" />
              <line x1="3" y1="21" x2="10" y2="14" />
            </svg>
            <!-- Collapse icon -->
            <svg
              v-else
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
            >
              <polyline points="4 8 4 4 8 4" />
              <polyline points="20 16 20 20 16 20" />
              <line x1="4" y1="4" x2="9" y2="9" />
              <line x1="20" y1="20" x2="15" y2="15" />
            </svg>
          </button>

          <!-- Read mode: show created/updated info + Edit button -->
          <template v-if="isPreview && !isNewNote">
            <span class="note-meta-text">
              {{ editor.wordCount }} words
            </span>
            <span class="note-meta-divider">·</span>
            <span class="note-meta-text">
              Updated {{ editor.updatedAt }}
            </span>
            <button class="btn-edit" @click="enterEditMode">
              <svg
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
                aria-hidden="true"
              >
                <path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z" />
                <path d="m15 5 4 4" />
              </svg>
              Edit
            </button>
          </template>

          <!-- Edit mode: dirty indicator + Save -->
          <template v-else>
            <span v-if="editor.isDirty && !editor.isSaving" class="dirty-indicator">
              Unsaved
            </span>
            <button
              class="btn-save"
              :disabled="editor.isSaving || !editor.isDirty"
              @click="handleSave"
            >
              {{ editor.isSaving ? "Saving..." : "Save" }}
            </button>
          </template>
        </div>
      </header>

      <!-- Main layout: editor card + side panel -->
      <div class="editor-layout">
        <!-- Editor card -->
        <div class="editor-card">
        <!-- Title -->
        <input
          v-model="editor.title"
          class="editor-title"
          :class="{ 'editor-title--readonly': isPreview }"
          type="text"
          placeholder="Untitled"
          :readonly="isPreview"
          @input="editor.markDirty()"
        />

        <!-- Toolbar (edit mode only) -->
        <div v-if="!isPreview" class="editor-toolbar">
        <div class="toolbar-group">
          <button
            v-for="btn in toolbarButtons"
            :key="btn.syntax"
            class="toolbar-btn"
            :title="btn.title"
            type="button"
            @click="insertMarkdown(btn.syntax)"
          >
            {{ btn.label }}
          </button>
        </div>

        <button
          class="toggle-preview-btn"
          type="button"
          @click="isPreview = !isPreview"
        >
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
          >
            <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8Z" />
            <circle cx="12" cy="12" r="3" />
          </svg>
          Preview
        </button>
      </div>

      <!-- Read mode bar: just show status -->
      <div v-else-if="!isNewNote" class="editor-toolbar editor-toolbar--read">
        <span class="read-badge">Read only</span>
      </div>

      <!-- Editor / Preview area -->
      <div
        class="editor-body"
        :class="{ 'editor-body--dragover': isDragging }"
        @dragover.prevent="onDragOver"
        @dragleave="onDragLeave"
        @drop="onDrop"
      >
        <div v-if="isDragging" class="drop-overlay">
          <span class="drop-text">释放以上传文件</span>
        </div>
        <textarea
          v-if="!isPreview"
          :value="editor.content"
          class="editor-textarea"
          placeholder="Start writing in Markdown..."
          @input="onContentInput"
          @paste="onPaste"
        />
        <MarkdownPreview v-else :content="editor.content" />
        </div>
      </div><!-- .editor-card -->

      <!-- Right side panel -->
      <aside v-if="showSidePanel" class="editor-side-panel">
        <div class="panel-section">
          <TagSelector
            :model-value="editor.selectedTags"
            :disabled="isPreview"
            @update:model-value="editor.selectedTags = $event"
          />
        </div>
        <div class="panel-section">
          <CategorySelector
            :model-value="editor.selectedCategoryId"
            :disabled="isPreview"
            @update:model-value="editor.setCategory($event)"
          />
        </div>
        <div class="panel-section" v-if="!isNewNote">
          <AttachmentList />
        </div>
      </aside>
      </div><!-- .editor-layout -->
    </template>
  </div>
</template>

<style scoped>
.editor-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 16px 32px 48px;
}

.editor-page--fullscreen {
  position: fixed;
  inset: 0;
  z-index: 100;
  max-width: none;
  padding: 24px 32px;
  background: var(--bg-root);
  overflow-y: auto;
}

.editor-page--fullscreen .editor-layout {
  max-width: 1100px;
  margin: 0 auto;
}

/* ─── Layout ─── */
.editor-layout {
  display: flex;
  gap: 20px;
  align-items: flex-start;
}

.editor-card {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  min-height: calc(100vh - 140px);
  background: var(--card-bg);
  border-radius: var(--radius-lg);
  box-shadow: var(--card-shadow);
  border: var(--card-border);
  padding: 40px 48px;
}

/* ─── Side panel ─── */
.editor-side-panel {
  width: 220px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.panel-section {
  padding: 16px;
  background: var(--card-bg);
  border-radius: var(--radius-md);
  border: var(--card-border);
}

/* ─── Error ─── */
.editor-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 300px;
  gap: 16px;
  color: var(--text-secondary);
}

/* ─── Top bar ─── */
.editor-topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  height: 48px;
}

.btn-back {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 6px 10px;
  background: transparent;
  color: var(--text-secondary);
  border: none;
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 500;
  font-family: inherit;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.btn-back:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.btn-back svg {
  width: 18px;
  height: 18px;
}

.editor-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.btn-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  padding: 0;
  background: transparent;
  color: var(--text-muted);
  border: none;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.btn-icon:hover {
  background: var(--bg-hover);
  color: var(--text-secondary);
}

.btn-icon svg {
  width: 18px;
  height: 18px;
}

.dirty-indicator {
  font-size: var(--fs-xs);
  color: var(--text-muted);
  font-style: italic;
}

.note-meta-text {
  font-size: var(--fs-xs);
  color: var(--text-muted);
}

.note-meta-divider {
  font-size: var(--fs-xs);
  color: var(--border-default);
}

.btn-edit,
.btn-save {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 6px 16px;
  background: var(--accent);
  color: #ffffff;
  border: none;
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 600;
  font-family: inherit;
  cursor: pointer;
  transition: background var(--transition-base), opacity var(--transition-fast);
}

.btn-edit:hover,
.btn-save:hover:not(:disabled) {
  background: var(--accent-hover);
}

.btn-save:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-edit svg {
  width: 15px;
  height: 15px;
}

/* ─── Title ─── */
.editor-title {
  display: block;
  width: 100%;
  padding: 0;
  background: transparent;
  border: none;
  outline: none;
  font-size: 28px;
  font-weight: 700;
  font-family: inherit;
  color: var(--text-primary);
  letter-spacing: -0.5px;
  line-height: 1.3;
  margin-bottom: 16px;
}

.editor-title::placeholder {
  color: var(--text-muted);
}

.editor-title--readonly {
  cursor: default;
}

/* ─── Toolbar ─── */
.editor-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-bottom: 12px;
  margin-bottom: 12px;
  border-bottom: 1px solid var(--border-subtle);
}

.editor-toolbar--read {
  border-bottom-style: dashed;
}

.toolbar-group {
  display: flex;
  align-items: center;
  gap: 2px;
}

.toolbar-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 32px;
  height: 32px;
  padding: 0 6px;
  background: transparent;
  color: var(--text-secondary);
  border: none;
  border-radius: var(--radius-sm);
  font-size: var(--fs-xs);
  font-weight: 600;
  font-family: var(--font-sans);
  cursor: pointer;
  transition: all var(--transition-fast);
  white-space: nowrap;
}

.toolbar-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.read-badge {
  font-size: var(--fs-xs);
  color: var(--text-muted);
  padding: 3px 10px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
}

.toggle-preview-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 5px 12px;
  background: transparent;
  color: var(--text-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 500;
  font-family: inherit;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.toggle-preview-btn:hover {
  background: var(--bg-hover);
}

.toggle-preview-btn--active {
  background: var(--bg-active);
  color: var(--accent);
  border-color: var(--border-accent);
}

.toggle-preview-btn svg {
  width: 16px;
  height: 16px;
}

/* ─── Editor body ─── */
.editor-body {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.editor-textarea {
  display: block;
  width: 100%;
  flex: 1;
  min-height: 500px;
  padding: 0;
  background: transparent;
  border: none;
  outline: none;
  resize: vertical;
  font-size: var(--fs-base);
  font-family: var(--font-sans);
  color: var(--text-primary);
  line-height: var(--lh-relaxed);
}

.editor-textarea::placeholder {
  color: var(--text-muted);
}

/* ─── Drop overlay ─── */
.editor-body--dragover {
  position: relative;
}

.drop-overlay {
  position: absolute;
  inset: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(var(--accent-rgb, 0.08), 0.05);
  border: 2px dashed var(--accent, #b8860b);
  border-radius: var(--radius-md, 8px);
  pointer-events: none;
}

.drop-text {
  font-size: var(--fs-xl, 18px);
  font-weight: 600;
  color: var(--accent, #b8860b);
}
</style>
