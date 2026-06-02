<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useEditorStore } from "@/stores/editor";
import { useAttachmentsStore } from "@/stores/attachments";
import { useNotesStore } from "@/stores/notes";
import MarkdownPreview from "@/components/note/MarkdownPreview.vue";
import TagSelector from "@/components/common/TagSelector.vue";
import CategorySelector from "@/components/common/CategorySelector.vue";
import AttachmentList from "@/components/note/AttachmentList.vue";
import ResonatePanel from "@/components/discovery/ResonatePanel.vue";
import { useResponsive } from "@/composables/useResponsive";
import { useLanguage } from "@/composables/useLanguage";

const route = useRoute();
const { t, locale } = useLanguage();
const router = useRouter();
const editor = useEditorStore();
const attachmentsStore = useAttachmentsStore();
const notesStore = useNotesStore();
const { isMobile } = useResponsive();

// Mobile 下默认隐藏侧面板，窗口大小变化时自动收起
const showSidePanel = ref(!isMobile.value);

watch(isMobile, (mobile) => {
  if (mobile) {
    showSidePanel.value = false;
  }
});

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
  // 仅编辑模式支持拖拽上传
  if (isPreview.value) return;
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
  // 仅编辑模式支持拖拽上传
  if (isPreview.value) return;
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
  // 仅编辑模式支持粘贴上传
  if (isPreview.value) return;
  if (!e.clipboardData?.files.length) return;
  const file = e.clipboardData.files[0];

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
  const attachment = await attachmentsStore.uploadFile(file, noteId);
  if (attachment) {
    insertAttachmentMarkdown(attachment);
  }
}

function insertAttachmentMarkdown(attachment: { original_name: string; id: string }) {
  const textarea = document.querySelector(".editor-textarea") as HTMLTextAreaElement;
  if (!textarea) return;

  const url = attachmentsStore.getDownloadUrl(attachment.id, attachment.original_name);
  const name = attachment.original_name;
  // 图片用 ![]() 语法，其他文件用 []() 链接语法
  const isImage = /\.(png|jpg|jpeg|gif|svg|webp|bmp|ico)$/i.test(name);
  const md = isImage
    ? `![${name}](${url})\n`
    : `[${name}](${url})\n`;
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

// ── Delete note ──────────────────────────────────────────────────

const isDeleting = ref(false);

async function handleDelete() {
  if (!editor.noteId || isNewNote.value) return;
  if (!window.confirm(t("note.confirmDelete"))) return;

  isDeleting.value = true;
  try {
    await notesStore.deleteNote(editor.noteId);
    router.push("/notes");
  } catch (e: any) {
    alert(e?.message || "删除失败，请重试");
  } finally {
    isDeleting.value = false;
  }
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
      <button class="btn-back" @click="goBack">← {{ locale === "zh-CN" ? "返回笔记列表" : "Back to notes" }}</button>
    </div>

    <template v-else>
      <!-- Top bar -->
      <header class="editor-topbar">
        <!-- Left: Back -->
        <div class="topbar-left">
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
            <span class="btn-back__label">{{ t("nav.notes") }}</span>
          </button>
        </div>

        <!-- Center: Title -->
        <div class="topbar-center">
          <span class="topbar-title" :class="{ 'topbar-title--empty': !editor.title }">
            {{ editor.title || t("note.untitled") }}
          </span>
        </div>

        <!-- Right: Actions -->
        <div class="topbar-right">
          <button
            class="btn-icon"
            :title="showSidePanel ? t('editor.hidePanel') : t('editor.showPanel')"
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

          <!-- Fullscreen toggle -->
          <button
            class="btn-icon"
            :title="isFullscreen ? t('editor.exitFullscreen') : t('editor.fullscreen')"
            @click="toggleFullscreen"
          >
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

          <!-- Read mode: meta + Edit -->
          <template v-if="isPreview && !isNewNote">
            <span class="note-meta-text">{{ editor.wordCount }} {{ t("note.words") }}</span>
            <span class="note-meta-divider">·</span>
            <span v-if="editor.isIndexed" class="note-meta-text" :title="editor.indexingStatus === 'failed' ? (editor.indexingError || '索引生成失败') : ''">
              {{ editor.indexingStatus === 'indexed' ? '🧬 ' + t('note.indexed') : editor.indexingStatus === 'failed' ? '🧬 ' + t('note.indexFailed') : '🧬 ' + t('note.indexing') }}
            </span>
            <span v-else class="note-meta-text" style="color: var(--text-muted)">🔒 未索引</span>
            <button
              class="btn-icon btn-pin"
              :class="{ 'btn-pin--active': editor.isPinned }"
              :title="editor.isPinned ? t('note.unpin') : t('note.pin')"
              @click="editor.togglePin()"
            >
              <svg viewBox="0 0 24 24" fill="currentColor">
                <path d="M16 12V4h1V2H7v2h1v8l-2 2v2h5.2v6h1.6v-6H18v-2l-2-2Z" />
              </svg>
            </button>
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
              {{ t("common.edit") }}
            </button>
            <button
              class="btn-delete"
              :disabled="isDeleting"
              @click="handleDelete"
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
                <polyline points="3 6 5 6 21 6" />
                <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" />
              </svg>
              {{ isDeleting ? (locale === 'zh-CN' ? '删除中…' : 'Deleting…') : t('common.delete') }}
            </button>
          </template>

          <!-- Edit mode: Save -->
          <template v-else>
            <span v-if="editor.isDirty && !editor.isSaving" class="dirty-indicator">{{ t("common.unsaved") }}</span>
            <button
              class="btn-save"
              :disabled="editor.isSaving || !editor.isDirty"
              @click="handleSave"
            >
              {{ editor.isSaving ? t("common.saving") : t("common.save") }}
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
          :placeholder="t('note.titlePlaceholder')"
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
          <span class="drop-text">{{ t('note.dropToUpload') }}</span>
        </div>
        <textarea
          v-if="!isPreview"
          :value="editor.content"
          class="editor-textarea"
          :placeholder="t('note.contentPlaceholder')"
          @input="onContentInput"
          @paste="onPaste"
        />
        <MarkdownPreview v-else :content="editor.content" />
        </div>
      </div><!-- .editor-card -->

      <!-- Right side panel -->
      <aside v-if="showSidePanel" class="editor-side-panel">
        <div class="panel-section">
          <label class="index-toggle">
            <input
              type="checkbox"
              :checked="editor.isIndexed"
              :disabled="isPreview"
              @change="editor.toggleIndexed()"
            />
            <span>{{ t("note.enableIndex") }}</span>
          </label>
        </div>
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
          <AttachmentList :readonly="isPreview" />
        </div>
        <div class="panel-section" v-if="!isNewNote">
          <ResonatePanel />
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
  padding: 0 32px 48px;
}

.editor-page--fullscreen {
  position: fixed;
  inset: 0;
  z-index: 100;
  max-width: none;
  padding: 0 32px 24px;
  background: var(--bg-root);
  overflow-y: auto;
}

.editor-page--fullscreen .editor-topbar {
  padding-top: 24px;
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

.index-toggle {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: var(--fs-sm);
  color: var(--text-secondary);
  cursor: pointer;
}

.index-toggle input[type="checkbox"] {
  width: 16px;
  height: 16px;
  accent-color: var(--accent);
  cursor: pointer;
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
  margin-bottom: 20px;
  min-height: 48px;
  position: sticky;
  top: 0;
  z-index: 10;
  background-color: var(--bg-root);
  padding: 16px 0 4px;
}

.topbar-left {
  flex: 0 0 120px;
  display: flex;
  align-items: center;
}

.topbar-center {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 0;
  padding: 0 12px;
}

.topbar-title {
  font-size: var(--fs-lg);
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 100%;
}

.topbar-title--empty {
  color: var(--text-muted);
  font-weight: 400;
}

.topbar-right {
  flex: 0 0 auto;
  display: flex;
  align-items: center;
  gap: 6px;
  justify-content: flex-end;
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

.btn-pin--active {
  color: var(--accent);
}

.btn-pin--active:hover {
  color: var(--accent-hover);
  background: var(--accent-soft, rgba(184, 134, 11, 0.1));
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

.btn-delete {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 6px 16px;
  background: transparent;
  color: var(--text-muted);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 500;
  font-family: inherit;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.btn-delete:hover:not(:disabled) {
  background: var(--error-soft);
  color: var(--error);
  border-color: var(--error);
}

.btn-delete:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-delete svg {
  width: 15px;
  height: 15px;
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

/* ═══════════════════════════════════════════
   Responsive — Tablet (640-1024px)
   ═══════════════════════════════════════════ */
@media (max-width: 1023px) {
  .editor-page {
    padding: 0 20px 40px;
  }

  .editor-topbar {
    padding-top: 12px;
  }

  .editor-card {
    padding: 28px 32px;
  }

  .editor-side-panel {
    width: 200px;
  }

  .editor-title {
    font-size: 24px;
  }
}

/* ═══════════════════════════════════════════
   Responsive — Mobile (< 640px)
   ═══════════════════════════════════════════ */
@media (max-width: 639px) {
  .editor-page {
    padding: 0 12px 32px;
    overflow-x: hidden;
    max-width: 100vw;
  }

  .editor-topbar {
    padding-top: 8px;
    margin-bottom: 12px;
    min-height: 40px;
  }

  .editor-page--fullscreen {
    padding: 0 16px 12px;
  }

  .editor-page--fullscreen .editor-topbar {
    padding-top: 12px;
  }

  .topbar-left {
    flex: 0 0 auto;
  }

  .topbar-center {
    display: none;
  }

  .btn-back__label {
    display: none;
  }

  .btn-back {
    padding: 6px;
  }

  .note-meta-text,
  .note-meta-divider {
    display: none;
  }

  .dirty-indicator {
    display: none;
  }

  /* 单列布局，侧面板在编辑区下方 */
  .editor-layout {
    flex-direction: column;
    gap: 12px;
  }

  .editor-card {
    padding: 20px 16px;
    min-height: 60vh;
    max-width: 100%;
    overflow-x: hidden;
  }

  .editor-side-panel {
    width: 100%;
    flex-direction: column;
    gap: 8px;
  }

  .panel-section {
    padding: 12px;
  }

  /* 标题缩小 */
  .editor-title {
    font-size: 20px;
    margin-bottom: 10px;
  }

  /* 工具栏横向滚动 */
  .editor-toolbar {
    padding-bottom: 8px;
    margin-bottom: 8px;
  }

  .toolbar-group {
    flex-wrap: nowrap;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
  }

  .toolbar-btn {
    flex-shrink: 0;
    min-width: 28px;
    height: 28px;
  }

  .toggle-preview-btn {
    flex-shrink: 0;
    font-size: var(--fs-xs);
    padding: 4px 10px;
  }

  /* 正文编辑区 */
  .editor-textarea {
    min-height: 350px;
    font-size: var(--fs-base);
  }

  /* 按钮简化 */
  .btn-save,
  .btn-edit,
  .btn-delete {
    padding: 5px 12px;
    font-size: var(--fs-xs);
  }

  .btn-edit svg,
  .btn-delete svg {
    width: 14px;
    height: 14px;
  }
}
</style>
