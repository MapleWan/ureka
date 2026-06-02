import { defineStore } from "pinia";
import { ref, computed } from "vue";
import api from "@/utils/api";
import type { DailyNote, CalendarResponse } from "@/types";

/** 获取今天的日期字符串 YYYY-MM-DD（本地时区） */
function todayStr(): string {
  return formatLocalDate(new Date());
}

/** 用本地时区格式化 Date 为 YYYY-MM-DD */
function formatLocalDate(d: Date): string {
  const year = d.getFullYear();
  const month = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

/** 解析日期字符串为 Date（本地时区午夜） */
function parseDate(dateStr: string): Date {
  const parts = dateStr.split("-");
  return new Date(+parts[0], +parts[1] - 1, +parts[2]);
}

/** 格式化日期为显示格式 */
function formatDisplayDate(dateStr: string): string {
  const d = parseDate(dateStr);
  const year = d.getFullYear();
  const month = d.getMonth() + 1;
  const day = d.getDate();
  const weekDayNames = ["日", "一", "二", "三", "四", "五", "六"];
  const weekDay = weekDayNames[d.getDay()];
  return `${year}年${month}月${day}日 星期${weekDay}`;
}

export const useDailyNotesStore = defineStore("dailyNotes", () => {
  const currentDate = ref(todayStr());
  const currentNote = ref<DailyNote | null>(null);
  const calendarDates = ref<string[]>([]);
  const isLoading = ref(false);
  const isSaving = ref(false);
  const isDirty = ref(false);
  const isGeneratingSummary = ref(false);
  const error = ref<string | null>(null);

  const formattedDate = computed(() => formatDisplayDate(currentDate.value));

  const isToday = computed(() => currentDate.value === todayStr());
  const hasNote = computed(() => currentNote.value !== null);

  /** 加载指定日期的笔记 */
  async function loadNote(date?: string) {
    const d = date || currentDate.value;
    currentDate.value = d;
    isLoading.value = true;
    error.value = null;

    try {
      const data = await api.get<DailyNote>(`/daily?date=${d}`);
      currentNote.value = data;
      isDirty.value = false;
    } catch (e: unknown) {
      // 404 表示该日期无笔记，正常情况
      currentNote.value = null;
      isDirty.value = false;
    } finally {
      isLoading.value = false;
    }
  }

  /** 保存当前日期的笔记 */
  async function saveNote(content: string, mood?: string | null): Promise<boolean> {
    const d = currentDate.value;
    isSaving.value = true;
    error.value = null;

    try {
      const body: Record<string, string | null> = { content };
      if (mood !== undefined) {
        body.mood = mood;
      }
      const data = await api.put<DailyNote>(`/daily?date=${d}`, body);
      currentNote.value = data;
      isDirty.value = false;
      return true;
    } catch (e: unknown) {
      error.value = e instanceof Error ? e.message : "保存失败";
      return false;
    } finally {
      isSaving.value = false;
    }
  }

  /** 加载月度日历（有笔记的日期） */
  async function fetchCalendar(month: string) {
    try {
      const data = await api.get<CalendarResponse>(
        `/daily/calendar?month=${month}`
      );
      calendarDates.value = data.dates;
    } catch {
      calendarDates.value = [];
    }
  }

  /** 导航到指定日期 */
  function navigateTo(date: string) {
    loadNote(date);
  }

  /** 导航到前一天 */
  function goToPrev() {
    const d = parseDate(currentDate.value);
    d.setDate(d.getDate() - 1);
    loadNote(formatLocalDate(d));
  }

  /** 导航到后一天（不超过今天） */
  function goToNext() {
    if (isToday.value) return;
    const d = parseDate(currentDate.value);
    d.setDate(d.getDate() + 1);
    loadNote(formatLocalDate(d));
  }

  /** 前往今天 */
  function goToToday() {
    loadNote(todayStr());
  }

  /** 生成 AI 摘要 */
  async function generateSummary(): Promise<boolean> {
    const d = currentDate.value;
    isGeneratingSummary.value = true;
    error.value = null;

    try {
      const data = await api.post<DailyNote>(`/daily/summarize?date=${d}`);
      currentNote.value = data;
      return true;
    } catch (e: unknown) {
      error.value = e instanceof Error ? e.message : "摘要生成失败";
      return false;
    } finally {
      isGeneratingSummary.value = false;
    }
  }

  /** 标记内容已修改 */
  function markDirty() {
    isDirty.value = true;
  }

  /** 获取当前月份字符串 YYYY-MM */
  function currentMonth(): string {
    return currentDate.value.slice(0, 7);
  }

  /** 检查指定日期是否有笔记 */
  function hasNoteOnDate(dateStr: string): boolean {
    return calendarDates.value.includes(dateStr);
  }

  function reset() {
    currentDate.value = todayStr();
    currentNote.value = null;
    calendarDates.value = [];
    isLoading.value = false;
    isSaving.value = false;
    isDirty.value = false;
    isGeneratingSummary.value = false;
    error.value = null;
  }

  return {
    currentDate,
    currentNote,
    calendarDates,
    isLoading,
    isSaving,
    isDirty,
    isGeneratingSummary,
    error,
    formattedDate,
    isToday,
    hasNote,
    loadNote,
    saveNote,
    fetchCalendar,
    navigateTo,
    goToPrev,
    goToNext,
    goToToday,
    generateSummary,
    markDirty,
    currentMonth,
    hasNoteOnDate,
    reset,
  };
});
