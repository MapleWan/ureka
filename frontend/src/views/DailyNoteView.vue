<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useDailyNotesStore } from "@/stores/dailyNotes";
import MarkdownPreview from "@/components/note/MarkdownPreview.vue";
import DateNavigator from "@/components/daily/DateNavigator.vue";
import MoodSelector from "@/components/daily/MoodSelector.vue";

const route = useRoute();
const router = useRouter();
const store = useDailyNotesStore();

const isPreview = ref(true); // default: read mode
const editContent = ref("");
const editMood = ref<string | null>(null);

/** 用本地时区格式化 Date 为 YYYY-MM-DD */
function formatLocalDate(d: Date): string {
  const year = d.getFullYear();
  const month = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function todayLocalStr(): string {
  return formatLocalDate(new Date());
}

const pageDate = computed(() => {
  const dateParam = route.params.date as string | undefined;
  return dateParam || todayLocalStr();
});

/** 只有今天和昨天的 daily 可以编辑 */
const canEdit = computed(() => {
  const today = new Date();
  const target = new Date(pageDate.value + "T00:00:00");
  const diffDays = Math.floor((today.getTime() - target.getTime()) / 86400000);
  return diffDays <= 1;
});

const dailyToolbarButtons = [
  { syntax: "bold", label: "B" },
  { syntax: "italic", label: "I" },
  { syntax: "h1", label: "H1" },
  { syntax: "h2", label: "H2" },
  { syntax: "code", label: "{ }" },
  { syntax: "quote", label: '"' },
  { syntax: "list", label: "•" },
];

// ── Lifecycle ──────────────────────────────────────────────────────

onMounted(async () => {
  await store.loadNote(pageDate.value);
  await store.fetchCalendar(store.currentMonth());
  window.addEventListener("keydown", onKeydown);
  window.addEventListener("beforeunload", onBeforeUnload);
});

onUnmounted(() => {
  window.removeEventListener("keydown", onKeydown);
  window.removeEventListener("beforeunload", onBeforeUnload);
});

// React to route date changes
watch(
  () => route.params.date,
  async (newDate) => {
    const d = (newDate as string) || todayLocalStr();
    await store.loadNote(d);
    await store.fetchCalendar(d.slice(0, 7));
    isPreview.value = true;
  }
);

// When store date changes (from DateNavigator), update the route
watch(
  () => store.currentDate,
  (newDate) => {
    if (newDate !== pageDate.value) {
      const today = todayLocalStr();
      if (newDate === today) {
        router.replace("/daily");
      } else {
        router.replace(`/daily/${newDate}`);
      }
    }
  }
);

// ── Keyboard ────────────────────────────────────────────────────────

function onKeydown(e: KeyboardEvent) {
  if ((e.metaKey || e.ctrlKey) && e.key === "s") {
    e.preventDefault();
    handleSave();
  }
}

function onBeforeUnload(e: BeforeUnloadEvent) {
  if (store.isDirty) {
    e.preventDefault();
    e.returnValue = "";
  }
}

// ── Actions ─────────────────────────────────────────────────────────

function enterEditMode() {
  editContent.value = store.currentNote?.content || "";
  editMood.value = store.currentNote?.mood || null;
  isPreview.value = false;
}

async function handleSave() {
  const content = editContent.value;
  const mood = editMood.value;
  const success = await store.saveNote(content, mood);
  if (success) {
    isPreview.value = true;
  }
}

function onContentInput(e: Event) {
  const target = e.target as HTMLTextAreaElement;
  editContent.value = target.value;
  store.markDirty();
}

// ── Toolbar ─────────────────────────────────────────────────────────

function insertMarkdown(syntax: string) {
  const textarea = document.querySelector(".daily-textarea") as HTMLTextAreaElement;
  if (!textarea) return;

  textarea.focus();
  const start = textarea.selectionStart;
  const end = textarea.selectionEnd;
  const selected = textarea.value.substring(start, end);

  const replacements: Record<string, string> = {
    bold: `**${selected || "bold"}**`,
    italic: `*${selected || "italic"}*`,
    h1: `# ${selected || "Heading 1"}`,
    h2: `## ${selected || "Heading 2"}`,
    h3: `### ${selected || "Heading 3"}`,
    code: "```\n" + (selected || "code") + "\n```",
    quote: `> ${selected || "quote"}`,
    list: `- ${selected || "item"}`,
  };

  textarea.setRangeText(replacements[syntax] || "", start, end, "end");
  textarea.dispatchEvent(new Event("input", { bubbles: true }));
}
</script>

<template>
  <div class="daily-page">
    <div class="daily-layout">
      <!-- Left sidebar: Date Navigator -->
      <aside class="daily-sidebar">
        <DateNavigator :date="pageDate" />
      </aside>

      <!-- Main content -->
      <div class="daily-main">
        <!-- Header -->
        <header class="daily-header">
          <h1 class="daily-title">{{ store.formattedDate }}</h1>
          <div class="daily-header-actions">
            <template v-if="isPreview">
              <span v-if="!canEdit" class="readonly-badge">只读</span>
              <button v-if="canEdit" class="btn-edit" @click="enterEditMode">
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
                编辑
              </button>
            </template>
            <template v-else>
              <span v-if="store.isDirty && !store.isSaving" class="dirty-indicator">
                未保存
              </span>
              <button
                class="btn-save"
                :disabled="store.isSaving"
                @click="handleSave"
              >
                {{ store.isSaving ? "保存中..." : "保存" }}
              </button>
            </template>
          </div>
        </header>

        <!-- Mood Selector -->
        <MoodSelector
          :model-value="isPreview ? store.currentNote?.mood || null : editMood"
          :disabled="isPreview"
          @update:model-value="
            (val) => {
              editMood = val;
              store.markDirty();
            }
          "
        />

        <!-- AI Summary placeholder -->
        <div class="ai-summary-placeholder" v-if="isPreview">
          <span class="ai-placeholder-icon">✨</span>
          <span class="ai-placeholder-text">AI 摘要将在 Phase 8 上线后可用</span>
        </div>

        <!-- Loading -->
        <div v-if="store.isLoading" class="daily-loading">
          <p>加载中...</p>
        </div>

        <!-- Content -->
        <template v-else>
          <!-- Edit mode toolbar -->
          <div v-if="!isPreview" class="daily-toolbar">
            <div class="toolbar-group">
              <button
                v-for="btn in dailyToolbarButtons"
                :key="btn.syntax"
                class="toolbar-btn"
                type="button"
                @click="insertMarkdown(btn.syntax)"
              >
                {{ btn.label }}
              </button>
            </div>
            <button class="toggle-preview-btn" type="button" @click="isPreview = !isPreview">
              预览
            </button>
          </div>

          <!-- Edit mode -->
          <div v-if="!isPreview" class="daily-editor-body">
            <textarea
              :value="editContent"
              class="daily-textarea"
              placeholder="今天发生了什么？..."
              @input="onContentInput"
            />
          </div>

          <!-- Preview mode -->
          <div v-else class="daily-preview-body">
            <MarkdownPreview v-if="store.currentNote?.content" :content="store.currentNote.content" />
            <div v-else class="daily-empty">
              <span class="empty-icon">📝</span>
              <p class="empty-text">{{ canEdit ? '今天还没有笔记' : '此日期无笔记' }}</p>
              <button v-if="canEdit" class="btn-start-writing" @click="enterEditMode">
                开始写作
              </button>
            </div>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<style scoped>
.daily-page {
  max-width: var(--content-max);
  margin: 0 auto;
  padding: 24px 32px 48px;
}

.daily-layout {
  display: flex;
  gap: 24px;
  align-items: flex-start;
}

/* ── Sidebar ── */
.daily-sidebar {
  width: 240px;
  flex-shrink: 0;
  position: sticky;
  top: 24px;
}

/* ── Main ── */
.daily-main {
  flex: 1;
  min-width: 0;
  background: var(--card-bg);
  border-radius: var(--radius-lg);
  box-shadow: var(--card-shadow);
  border: var(--card-border);
  padding: 32px 40px;
  min-height: calc(100vh - 140px);
}

/* ── Header ── */
.daily-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.daily-title {
  font-size: var(--fs-3xl, 24px);
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
}

.daily-header-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.dirty-indicator {
  font-size: var(--fs-xs);
  color: var(--text-muted);
  font-style: italic;
}

.readonly-badge {
  font-size: var(--fs-xs);
  color: var(--text-muted);
  padding: 4px 12px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
}

.btn-edit,
.btn-save {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 6px 16px;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  font-weight: 600;
  font-family: inherit;
  cursor: pointer;
}

.btn-edit svg {
  width: 15px;
  height: 15px;
}

.btn-save:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* ── AI placeholder ── */
.ai-summary-placeholder {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 12px;
  margin-bottom: 16px;
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  border: 1px dashed var(--border-default);
}

.ai-placeholder-icon {
  font-size: 14px;
}

.ai-placeholder-text {
  font-size: var(--fs-xs, 12px);
  color: var(--text-muted);
}

/* ── Loading ── */
.daily-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 200px;
  color: var(--text-muted);
}

/* ── Toolbar ── */
.daily-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-bottom: 12px;
  margin-bottom: 12px;
  border-bottom: 1px solid var(--border-subtle);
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
  cursor: pointer;
}

.toolbar-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.toggle-preview-btn {
  padding: 5px 12px;
  background: transparent;
  color: var(--text-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  font-size: var(--fs-sm);
  cursor: pointer;
}

/* ── Editor body ── */
.daily-editor-body {
  flex: 1;
}

.daily-textarea {
  display: block;
  width: 100%;
  min-height: 400px;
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

.daily-textarea::placeholder {
  color: var(--text-muted);
}

/* ── Preview body ── */
.daily-preview-body {
  min-height: 200px;
}

/* ── Empty ── */
.daily-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px 0;
  gap: 12px;
}

.empty-icon {
  font-size: 36px;
  opacity: 0.4;
}

.empty-text {
  font-size: var(--fs-md, 15px);
  color: var(--text-muted);
}

.btn-start-writing {
  padding: 8px 20px;
  background: var(--accent);
  color: #fff;
  border: none;
  border-radius: var(--radius-md);
  font-size: var(--fs-sm);
  font-weight: 600;
  font-family: inherit;
  cursor: pointer;
}
</style>
