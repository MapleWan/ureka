<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useDailyNotesStore } from "@/stores/dailyNotes";
import MarkdownPreview from "@/components/note/MarkdownPreview.vue";
import DateNavigator from "@/components/daily/DateNavigator.vue";
import MoodSelector from "@/components/daily/MoodSelector.vue";
import { useLanguage } from "@/composables/useLanguage";

const route = useRoute();
const router = useRouter();
const store = useDailyNotesStore();
const { t } = useLanguage();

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

async function generateSummary() {
  await store.generateSummary();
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
  <div class="max-w-[var(--content-max)] mx-auto px-4 py-6 sm:px-6 sm:py-8 lg:px-8">
    <!-- responsive: mobile 垂直堆叠，tablet+ 水平并排 -->
    <div class="flex flex-col gap-4 sm:flex-row sm:gap-6 sm:items-start">
      <!-- Left sidebar: Date Navigator（mobile 全宽，tablet+ 240px） -->
      <aside class="w-full sm:w-60 sm:flex-shrink-0 sm:sticky sm:top-6">
        <DateNavigator :date="pageDate" />
      </aside>

      <!-- Main content -->
      <div class="flex-1 min-w-0 bg-bg-card rounded-lg shadow-md p-5 sm:p-8 lg:p-10 min-h-[calc(100vh-140px)]">
        <!-- Header（responsive: mobile 换行） -->
        <header class="flex items-center justify-between mb-5 flex-wrap gap-2">
          <h1 class="text-2xl sm:text-3xl font-700 text-text-primary">{{ store.formattedDate }}</h1>
          <div class="flex items-center gap-2.5">
            <template v-if="isPreview">
              <span v-if="!canEdit" class="text-xs text-text-muted px-3 py-1 bg-bg-hover rounded-full">只读</span>
              <button v-if="canEdit" class="btn-new" @click="enterEditMode">
                <svg
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                  aria-hidden="true"
                  class="w-4 h-4"
                >
                  <path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z" />
                  <path d="m15 5 4 4" />
                </svg>
                编辑
              </button>
            </template>
            <template v-else>
              <span v-if="store.isDirty && !store.isSaving" class="text-xs text-text-muted italic">
                未保存
              </span>
              <button
                class="btn-primary text-sm"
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

        <!-- AI Summary -->
        <div
          v-if="isPreview && store.currentNote"
          class="ai-summary mb-4 px-4 py-3 rounded-lg border-1 border-dashed"
          :style="store.currentNote.ai_summary
            ? { borderColor: 'var(--accent)', background: 'var(--accent-soft)' }
            : { borderColor: 'var(--border-default)', background: 'var(--bg-secondary)' }"
        >
          <!-- 已有摘要：展示内容 -->
          <template v-if="store.currentNote.ai_summary">
            <div class="flex items-center justify-between mb-1.5">
              <div class="flex items-center gap-1.5">
                <span class="text-sm">✨</span>
                <span class="text-xs font-600 text-text-secondary">{{ t('daily.aiSummary') }}</span>
              </div>
              <button
                class="text-xs text-text-muted hover:text-accent bg-transparent border-none cursor-pointer px-1.5 py-0.5 rounded transition-base"
                :disabled="store.isGeneratingSummary"
                :title="t('daily.generateSummary')"
                @click="generateSummary"
              >
                {{ store.isGeneratingSummary ? t('daily.generatingSummary') : '🔄 ' + t('daily.generateSummary') }}
              </button>
            </div>
            <p class="text-sm text-text-primary leading-relaxed m-0">{{ store.currentNote.ai_summary }}</p>
          </template>
          <!-- 无摘要：显示占位 + 生成按钮 -->
          <template v-else>
            <div class="flex items-center justify-between">
              <div class="flex items-center gap-1.5">
                <span class="text-sm">✨</span>
                <span class="text-xs text-text-muted">{{ t('daily.summaryNotAvailable') }}</span>
              </div>
              <button
                class="text-xs font-500 px-3 py-1.5 rounded-full border-none cursor-pointer transition-base"
                :style="store.isGeneratingSummary
                  ? { color: 'var(--text-muted)', background: 'var(--bg-hover)', cursor: 'wait' }
                  : { color: 'var(--accent)', background: 'var(--accent-soft)' }"
                :disabled="store.isGeneratingSummary"
                @click="generateSummary"
              >
                {{ store.isGeneratingSummary ? t('daily.generatingSummary') : t('daily.generateSummary') }}
              </button>
            </div>
          </template>
        </div>

        <!-- Loading -->
        <div v-if="store.isLoading" class="flex items-center justify-center min-h-50 text-text-muted">
          <p>加载中...</p>
        </div>

        <!-- Content -->
        <template v-else>
          <!-- Edit mode toolbar -->
          <div v-if="!isPreview" class="flex items-center justify-between pb-3 mb-3 border-b-1 border-border-subtle">
            <div class="flex items-center gap-0.5">
              <button
                v-for="btn in dailyToolbarButtons"
                :key="btn.syntax"
                class="inline-flex items-center justify-center min-w-8 h-8 px-1.5 bg-transparent text-text-secondary border-none rounded-sm text-xs font-600 cursor-pointer hover:bg-bg-hover hover:text-text-primary"
                type="button"
                @click="insertMarkdown(btn.syntax)"
              >
                {{ btn.label }}
              </button>
            </div>
            <button class="px-3 py-1.25 bg-transparent text-text-secondary border-1 border-border-subtle rounded-sm text-sm cursor-pointer" type="button" @click="isPreview = !isPreview">
              预览
            </button>
          </div>

          <!-- Edit mode -->
          <div v-if="!isPreview" class="flex-1">
            <textarea
              :value="editContent"
              class="daily-textarea"
              placeholder="今天发生了什么？..."
              @input="onContentInput"
            />
          </div>

          <!-- Preview mode -->
          <div v-else class="min-h-50">
            <MarkdownPreview v-if="store.currentNote?.content" :content="store.currentNote.content" />
            <div v-else class="flex flex-col items-center justify-center py-12 gap-3">
              <span class="text-4xl opacity-40">📝</span>
              <p class="text-md text-text-muted">{{ canEdit ? '今天还没有笔记' : '此日期无笔记' }}</p>
              <button v-if="canEdit" class="btn-primary" @click="enterEditMode">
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
/* ─── 编辑器 textarea（含 ::placeholder 伪元素，不适合原子类） ─── */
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
</style>
