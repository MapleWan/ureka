<script setup lang="ts">
import { ref, watch, onMounted, onUnmounted, nextTick } from "vue";
import { useRouter } from "vue-router";
import { useSearchStore } from "@/stores/search";
import api from "@/utils/api";
import type { Note } from "@/types";

const props = defineProps<{
  visible: boolean;
}>();

const emit = defineEmits<{
  (e: "close"): void;
}>();

const router = useRouter();
const searchStore = useSearchStore();

const inputRef = ref<HTMLInputElement | null>(null);
const resultsRef = ref<HTMLDivElement | null>(null);
const localQuery = ref("");
const localResults = ref<Note[]>([]);
const localTotal = ref(0);
const localLoading = ref(false);
const selectedIndex = ref(-1);

let debounceTimer: ReturnType<typeof setTimeout> | null = null;
let abortController: AbortController | null = null;

// 自动聚焦
watch(
  () => props.visible,
  async (v) => {
    if (v) {
      localQuery.value = "";
      localResults.value = [];
      selectedIndex.value = -1;
      await nextTick();
      inputRef.value?.focus();
    }
  }
);

// 搜索逻辑（带防抖）
function onInput() {
  selectedIndex.value = -1;
  if (debounceTimer) clearTimeout(debounceTimer);

  const q = localQuery.value.trim();
  if (!q) {
    localResults.value = [];
    localTotal.value = 0;
    localLoading.value = false;
    return;
  }

  localLoading.value = true;
  debounceTimer = setTimeout(async () => {
    // 取消前一次请求
    if (abortController) abortController.abort();
    abortController = new AbortController();

    try {
      const data = await api.get<{ items: Note[]; total: number }>("/search", {
        q: q,
        page: "1",
        page_size: "5",
      });
      localResults.value = data.items;
      localTotal.value = data.total;
    } catch (e: unknown) {
      // 忽略取消的请求
      if (e instanceof DOMException && e.name === "AbortError") return;
      localResults.value = [];
    } finally {
      localLoading.value = false;
    }
  }, 300);
}

// 键盘导航
function onKeyDown(e: KeyboardEvent) {
  if (e.key === "ArrowDown") {
    e.preventDefault();
    if (selectedIndex.value < localResults.value.length - 1) {
      selectedIndex.value++;
      scrollToSelected();
    }
  } else if (e.key === "ArrowUp") {
    e.preventDefault();
    if (selectedIndex.value > 0) {
      selectedIndex.value--;
      scrollToSelected();
    }
  } else if (e.key === "Enter") {
    e.preventDefault();
    if (selectedIndex.value >= 0 && localResults.value[selectedIndex.value]) {
      openNote(localResults.value[selectedIndex.value].id);
    } else if (localQuery.value.trim()) {
      // 没有选中结果时，跳转搜索结果页
      goToSearch();
    }
  } else if (e.key === "Escape") {
    emit("close");
  }
}

function scrollToSelected() {
  nextTick(() => {
    const items = resultsRef.value?.querySelectorAll(".search-result-item");
    if (items && items[selectedIndex.value]) {
      (items[selectedIndex.value] as HTMLElement).scrollIntoView({
        block: "nearest",
      });
    }
  });
}

function openNote(id: string) {
  emit("close");
  router.push(`/notes/${id}`);
}

function goToSearch() {
  emit("close");
  const q = localQuery.value.trim();
  if (q) {
    router.push(`/search?q=${encodeURIComponent(q)}`);
  }
}

// 高亮关键词
function highlightText(text: string): string {
  const q = localQuery.value.trim();
  if (!q) return text;
  const escaped = q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const regex = new RegExp(`(${escaped})`, "gi");
  return text.replace(regex, "<mark>$1</mark>");
}

// 格式化日期
function formatDate(dateStr: string): string {
  const d = new Date(dateStr);
  const now = new Date();
  const diff = now.getTime() - d.getTime();
  const minutes = Math.floor(diff / 60000);
  const hours = Math.floor(diff / 3600000);
  const days = Math.floor(diff / 86400000);

  if (minutes < 1) return "刚刚";
  if (minutes < 60) return `${minutes} 分钟前`;
  if (hours < 24) return `${hours} 小时前`;
  if (days < 7) return `${days} 天前`;
  return d.toLocaleDateString("zh-CN");
}

// 全局 Escape 监听（确保焦点不在 input 时也能关闭）
function onWindowKeyDown(e: KeyboardEvent) {
  if (e.key === "Escape" && props.visible) {
    emit("close");
  }
}

watch(
  () => props.visible,
  (v) => {
    if (v) {
      window.addEventListener("keydown", onWindowKeyDown);
    } else {
      window.removeEventListener("keydown", onWindowKeyDown);
    }
  }
);

// 清理
onUnmounted(() => {
  if (debounceTimer) clearTimeout(debounceTimer);
  if (abortController) abortController.abort();
  window.removeEventListener("keydown", onWindowKeyDown);
});
</script>

<template>
  <Teleport to="body">
    <Transition name="search-overlay">
      <div v-if="visible" class="search-overlay" @click.self="emit('close')">
        <div class="search-dialog" @click.stop>
          <!-- 搜索输入区 -->
          <div class="search-input-wrapper">
            <span class="search-input-icon">🔍</span>
            <input
              ref="inputRef"
              v-model="localQuery"
              type="text"
              class="search-input"
              placeholder="搜索笔记标题、内容..."
              @input="onInput"
              @keydown="onKeyDown"
            />
            <kbd class="search-kbd">ESC</kbd>
          </div>

          <!-- 搜索结果 -->
          <div ref="resultsRef" class="search-results">
            <!-- 加载骨架 -->
            <div v-if="localLoading" class="search-loading">
              <div v-for="i in 3" :key="i" class="search-skeleton-item">
                <div class="skeleton-line skeleton-title" />
                <div class="skeleton-line skeleton-excerpt" />
              </div>
            </div>

            <!-- 空结果 -->
            <div
              v-else-if="localQuery.trim() && !localLoading && localResults.length === 0"
              class="search-empty"
            >
              <span class="empty-icon">📭</span>
              <p>未找到与 "{{ localQuery.trim() }}" 相关的笔记</p>
            </div>

            <!-- 历史记录（无查询时） -->
            <div
              v-else-if="!localQuery.trim() && searchStore.searchHistory.length > 0"
              class="search-history"
            >
              <div class="search-section-title">最近搜索</div>
              <div
                v-for="(item, idx) in searchStore.searchHistory.slice(0, 5)"
                :key="idx"
                class="search-history-item"
                @click="localQuery = item; onInput()"
              >
                <span class="history-icon">🕐</span>
                <span>{{ item }}</span>
              </div>
            </div>

            <!-- 结果列表 -->
            <div v-else-if="localResults.length > 0" class="search-result-list">
              <div
                v-for="(note, idx) in localResults"
                :key="note.id"
                :class="[
                  'search-result-item',
                  { 'search-result-item--selected': idx === selectedIndex },
                ]"
                @click="openNote(note.id)"
                @mouseenter="selectedIndex = idx"
              >
                <div class="result-title-wrapper">
                  <span class="result-title" v-html="highlightText(note.title)" />
                  <span class="result-date">{{ formatDate(note.updated_at) }}</span>
                </div>
                <p class="result-excerpt" v-html="highlightText(note.excerpt)" />
                <div v-if="note.tags && note.tags.length > 0" class="result-tags">
                  <span
                    v-for="tag in note.tags"
                    :key="tag.id"
                    class="result-tag"
                    :style="{ background: tag.color + '20', color: tag.color }"
                  >
                    {{ tag.name }}
                  </span>
                </div>
              </div>

              <!-- 查看全部 -->
              <div v-if="localTotal > 5" class="search-view-all" @click="goToSearch">
                查看全部 {{ localTotal }} 条结果 →
              </div>
            </div>
          </div>

          <!-- 底部提示 -->
          <div class="search-footer">
            <span><kbd>↑↓</kbd> 导航</span>
            <span><kbd>Enter</kbd> 打开</span>
            <span><kbd>Esc</kbd> 关闭</span>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
/* 弹层容器 */
.search-overlay {
  position: fixed;
  inset: 0;
  z-index: 1000;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  padding-top: 15vh;
}

.search-dialog {
  width: 640px;
  max-width: 90vw;
  max-height: 70vh;
  background: var(--bg-primary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* 输入区 */
.search-input-wrapper {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-subtle);
}

.search-input-icon {
  font-size: 18px;
  flex-shrink: 0;
  opacity: 0.5;
}

.search-input {
  flex: 1;
  border: none;
  outline: none;
  background: transparent;
  font-size: 16px;
  color: var(--text-primary);
  font-family: inherit;
}

.search-input::placeholder {
  color: var(--text-muted);
}

.search-kbd {
  padding: 2px 8px;
  font-size: 11px;
  background: var(--bg-hover);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-xs);
  color: var(--text-muted);
  font-family: inherit;
}

/* 结果区 */
.search-results {
  flex: 1;
  overflow-y: auto;
  min-height: 60px;
  max-height: 400px;
}

/* 加载骨架 */
.search-skeleton-item {
  padding: 12px 20px;
}

.skeleton-line {
  height: 14px;
  background: var(--bg-hover);
  border-radius: var(--radius-xs);
  margin-bottom: 8px;
  animation: pulse 1.5s infinite;
}

.skeleton-title {
  width: 60%;
}

.skeleton-excerpt {
  width: 90%;
}

@keyframes pulse {
  0%, 100% { opacity: 0.4; }
  50% { opacity: 0.8; }
}

/* 空结果 */
.search-empty {
  text-align: center;
  padding: 40px 20px;
  color: var(--text-muted);
}

.empty-icon {
  font-size: 32px;
  display: block;
  margin-bottom: 8px;
}

/* 历史记录 */
.search-history {
  padding: 8px 0;
}

.search-section-title {
  padding: 8px 20px;
  font-size: var(--fs-xs);
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.search-history-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 20px;
  cursor: pointer;
  color: var(--text-secondary);
  font-size: var(--fs-sm);
  transition: background var(--transition-fast);
}

.search-history-item:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.history-icon {
  font-size: 12px;
  opacity: 0.5;
}

/* 结果列表 */
.search-result-list {
  padding: 4px 0;
}

.search-result-item {
  padding: 10px 20px;
  cursor: pointer;
  transition: background var(--transition-fast);
  border-left: 3px solid transparent;
}

.search-result-item--selected,
.search-result-item:hover {
  background: var(--bg-hover);
}

.search-result-item--selected {
  border-left-color: var(--accent);
}

.result-title-wrapper {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 4px;
}

.result-title {
  font-size: var(--fs-sm);
  font-weight: 600;
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.result-date {
  font-size: var(--fs-xs);
  color: var(--text-muted);
  flex-shrink: 0;
}

.result-excerpt {
  font-size: var(--fs-xs);
  color: var(--text-secondary);
  line-height: 1.5;
  margin: 0 0 6px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.result-tags {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.result-tag {
  font-size: 11px;
  padding: 1px 8px;
  border-radius: var(--radius-xs);
  font-weight: 500;
}

/* 查看全部 */
.search-view-all {
  padding: 12px 20px;
  text-align: center;
  font-size: var(--fs-sm);
  color: var(--accent);
  font-weight: 500;
  cursor: pointer;
  border-top: 1px solid var(--border-subtle);
  transition: background var(--transition-fast);
}

.search-view-all:hover {
  background: var(--bg-hover);
}

/* 底部提示栏 */
.search-footer {
  display: flex;
  gap: 20px;
  padding: 10px 20px;
  border-top: 1px solid var(--border-subtle);
  font-size: var(--fs-xs);
  color: var(--text-muted);
}

.search-footer kbd {
  padding: 1px 6px;
  background: var(--bg-hover);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-xs);
  font-family: inherit;
  font-size: 11px;
}

/* 过渡动画 */
.search-overlay-enter-active {
  transition: opacity 0.15s ease;
}
.search-overlay-leave-active {
  transition: opacity 0.1s ease;
}
.search-overlay-enter-from,
.search-overlay-leave-to {
  opacity: 0;
}
</style>

<style>
/* 全局样式：高亮 mark 标签 */
.search-result-item mark {
  background: var(--accent);
  color: white;
  padding: 1px 3px;
  border-radius: 2px;
}
</style>
