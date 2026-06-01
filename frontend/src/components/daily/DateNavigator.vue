<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useDailyNotesStore } from "@/stores/dailyNotes";

const store = useDailyNotesStore();

const props = defineProps<{
  date: string;
}>();

// 移动端日历折叠状态
const showCalendar = ref(false);

onMounted(() => {
  store.fetchCalendar(store.currentMonth());
});

// ── Build calendar grid ────────────────────────────────────────────

const currentYear = computed(() => parseInt(props.date.slice(0, 4)));
const currentMonth = computed(() => parseInt(props.date.slice(5, 7)));
const currentDay = computed(() => parseInt(props.date.slice(8, 10)));

const calendarDays = computed(() => {
  const year = currentYear.value;
  const month = currentMonth.value;

  const firstDay = new Date(year, month - 1, 1);
  const lastDay = new Date(year, month, 0);

  const startOffset = firstDay.getDay(); // 0=Sun
  const totalDays = lastDay.getDate();

  const days: { day: number; dateStr: string; isCurrentMonth: boolean }[] = [];

  // Previous month padding
  const prevLastDay = new Date(year, month - 1, 0).getDate();
  for (let i = startOffset - 1; i >= 0; i--) {
    const d = prevLastDay - i;
    const dateStr = formatDateStr(year, month - 1, d);
    days.push({ day: d, dateStr, isCurrentMonth: false });
  }

  // Current month
  for (let d = 1; d <= totalDays; d++) {
    const dateStr = formatDateStr(year, month, d);
    days.push({ day: d, dateStr, isCurrentMonth: true });
  }

  // Next month padding
  const remaining = 7 - (days.length % 7);
  if (remaining < 7) {
    for (let d = 1; d <= remaining; d++) {
      const dateStr = formatDateStr(year, month + 1, d);
      days.push({ day: d, dateStr, isCurrentMonth: false });
    }
  }

  return days;
});

const weekDays = ["日", "一", "二", "三", "四", "五", "六"];

// ── Nav bar display helpers ────────────────────────────────────────

const navDateText = computed(() => {
  return `${currentYear.value}年${currentMonth.value}月${currentDay.value}日`;
});

const navWeekdayText = computed(() => {
  const d = new Date(props.date + "T00:00:00");
  return `星期${weekDays[d.getDay()]}`;
});

// ── Helpers ─────────────────────────────────────────────────────────

function formatDateStr(year: number, month: number, day: number): string {
  const m = month < 1 ? 12 : month > 12 ? 1 : month;
  const adjustedYear = month < 1 ? year - 1 : month > 12 ? year + 1 : year;
  return `${adjustedYear}-${String(m).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
}

function hasNote(dateStr: string): boolean {
  return store.hasNoteOnDate(dateStr);
}

function formatLocalDate(d: Date): string {
  const year = d.getFullYear();
  const month = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function isToday(dateStr: string): boolean {
  return dateStr === formatLocalDate(new Date());
}

function isFuture(dateStr: string): boolean {
  return dateStr > formatLocalDate(new Date());
}

function isSelected(dateStr: string): boolean {
  return dateStr === props.date;
}

function onDayClick(dateStr: string) {
  if (isFuture(dateStr)) return;
  store.navigateTo(dateStr);
}
</script>

<template>
  <div class="date-navigator">
    <!-- Navigation bar -->
    <div class="nav-bar">
      <div class="nav-row">
        <button class="nav-btn" title="前一天" @click="store.goToPrev()">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="15 18 9 12 15 6"/></svg>
        </button>
        <span class="nav-date">{{ navDateText }}</span>
        <button class="nav-btn" title="后一天" :disabled="store.isToday" @click="store.goToNext()">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 18 15 12 9 6"/></svg>
        </button>
      </div>
      <div class="nav-row nav-row--sub">
        <span class="nav-weekday">{{ navWeekdayText }}</span>
        <button class="nav-today-btn" @click="store.goToToday()">今天</button>
        <!-- 移动端：展开/折叠日历按钮 -->
        <button class="nav-toggle-calendar flex sm:hidden" @click="showCalendar = !showCalendar">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" :class="{ 'rotate-180': showCalendar }">
            <polyline points="6 9 12 15 18 9"/>
          </svg>
        </button>
      </div>
    </div>

    <!-- Mini calendar（移动端默认折叠，平板+ 始终展开） -->
    <div class="calendar" :class="{ 'hidden': !showCalendar, 'sm:block': true }">
      <div class="calendar-month-label">
        {{ currentYear }}年{{ currentMonth }}月
      </div>
      <div class="calendar-weekdays">
        <span v-for="wd in weekDays" :key="wd" class="weekday">{{ wd }}</span>
      </div>
      <div class="calendar-grid">
        <button
          v-for="d in calendarDays"
          :key="d.dateStr"
          class="calendar-day"
          :class="{
            'calendar-day--other': !d.isCurrentMonth,
            'calendar-day--today': isToday(d.dateStr),
            'calendar-day--selected': isSelected(d.dateStr),
            'calendar-day--has-note': hasNote(d.dateStr),
            'calendar-day--future': isFuture(d.dateStr),
          }"
          :disabled="isFuture(d.dateStr)"
          @click="onDayClick(d.dateStr)"
        >
          <span class="day-number">{{ d.day }}</span>
          <span v-if="hasNote(d.dateStr) && d.isCurrentMonth" class="day-dot"></span>
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.date-navigator {
  background: var(--card-bg);
  border-radius: var(--radius-lg);
  border: var(--card-border);
  overflow: hidden;
}

.nav-bar {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 10px 16px 8px;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-subtle);
}

.nav-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.nav-row--sub {
  justify-content: center;
  gap: 8px;
}

.nav-btn {
  width: 28px;
  height: 28px;
  border: none;
  background: var(--card-bg);
  color: var(--text-secondary);
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.15s;
  flex-shrink: 0;
  padding: 0;
}

.nav-btn svg {
  width: 16px;
  height: 16px;
}

.nav-btn:hover:not(:disabled) {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.nav-btn:disabled {
  opacity: 0.25;
  cursor: default;
  pointer-events: none;
}

.nav-date {
  font-size: var(--fs-sm, 13px);
  font-weight: 600;
  color: var(--text-primary);
}

.nav-weekday {
  font-size: var(--fs-xs, 11px);
  color: var(--text-muted);
}

.nav-today-btn {
  padding: 3px 10px;
  border: 1px solid var(--accent);
  background: transparent;
  color: var(--accent);
  border-radius: var(--radius-full);
  font-size: var(--fs-xs, 11px);
  font-weight: 500;
  cursor: pointer;
  transition: all 0.15s;
}

.nav-today-btn:hover {
  background: var(--accent);
  color: #fff;
}

/* 移动端日历折叠切换按钮 */
.nav-toggle-calendar {
  width: 28px;
  height: 28px;
  border: none;
  background: var(--card-bg);
  color: var(--text-secondary);
  border-radius: var(--radius-sm);
  cursor: pointer;
  align-items: center;
  justify-content: center;
  transition: all 0.15s;
  padding: 0;
}

.nav-toggle-calendar svg {
  width: 16px;
  height: 16px;
  transition: transform 0.2s ease;
}

.nav-toggle-calendar:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

/* ── Calendar ── */
.calendar {
  padding: 12px 16px 16px;
}

.calendar-month-label {
  font-size: var(--fs-sm, 13px);
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 8px;
  text-align: center;
}

.calendar-weekdays {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  margin-bottom: 4px;
}

.weekday {
  text-align: center;
  font-size: var(--fs-xs, 11px);
  color: var(--text-muted);
  padding: 2px 0;
}

.calendar-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 2px;
}

.calendar-day {
  position: relative;
  aspect-ratio: 1;
  border: none;
  background: transparent;
  border-radius: var(--radius-sm);
  cursor: pointer;
  font-size: var(--fs-xs, 12px);
  color: var(--text-primary);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  transition: background-color 0.15s;
  padding: 0;
}

.calendar-day:hover:not(:disabled) {
  background: var(--bg-hover);
}

.calendar-day--other {
  color: var(--text-muted);
  opacity: 0.3;
  cursor: default;
}

.calendar-day--today {
  font-weight: 700;
  color: var(--accent);
}

.calendar-day--selected {
  background: var(--accent) !important;
  color: #fff !important;
}

.calendar-day--selected.calendar-day--today {
  background: var(--accent) !important;
}

.day-dot {
  position: absolute;
  bottom: 3px;
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: var(--accent);
}

.calendar-day--selected .day-dot {
  background: #fff;
}

.calendar-day--future {
  opacity: 0.25;
  cursor: default;
  pointer-events: none;
}
</style>
