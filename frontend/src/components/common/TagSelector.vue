<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useTagsStore } from "@/stores/tags";
import { useLanguage } from "@/composables/useLanguage";

const props = defineProps<{
  modelValue: Array<{ id: string; name: string; color: string }>;
  disabled?: boolean;
}>();

const emit = defineEmits<{
  (e: "update:modelValue", value: Array<{ id: string; name: string; color: string }>): void;
}>();

const tagsStore = useTagsStore();
const { t, locale } = useLanguage();
const showDropdown = ref(false);
const searchQuery = ref("");

onMounted(() => {
  tagsStore.fetchTags();
});

const availableTags = computed(() => {
  if (!searchQuery.value) return tagsStore.tags;
  const q = searchQuery.value.toLowerCase();
  return tagsStore.tags.filter((t) => t.name.toLowerCase().includes(q));
});

const selectedIds = computed(() => new Set(props.modelValue.map((t) => t.id)));

function toggleTag(tag: { id: string; name: string; color: string }) {
  if (selectedIds.value.has(tag.id)) {
    emit(
      "update:modelValue",
      props.modelValue.filter((t) => t.id !== tag.id)
    );
  } else {
    emit("update:modelValue", [...props.modelValue, tag]);
  }
}

function removeTag(tagId: string) {
  emit(
    "update:modelValue",
    props.modelValue.filter((t) => t.id !== tagId)
  );
}
</script>

<template>
  <div class="tag-selector">
    <label class="selector-label">{{ t("tag.title") }}</label>
    <div
      class="tag-selector__input"
      :class="{ 'tag-selector__input--disabled': disabled }"
      @click="!disabled && (showDropdown = !showDropdown)"
    >
      <div v-if="modelValue.length === 0" class="tag-selector__placeholder">
        {{ disabled ? t("tag.noTags") : (locale === "zh-CN" ? "选择标签…" : "Select tags…") }}
      </div>
      <div v-else class="tag-selector__pills">
        <span
          v-for="tag in modelValue"
          :key="tag.id"
          class="tag-pill"
          :style="{ background: tag.color + '22', color: tag.color, borderColor: tag.color + '44' }"
          @click.stop="!disabled && removeTag(tag.id)"
        >
          {{ tag.name }}
          <span v-if="!disabled" class="tag-pill__remove">&times;</span>
        </span>
      </div>
      <span v-if="!disabled" class="tag-selector__arrow" :class="{ 'tag-selector__arrow--open': showDropdown }">▾</span>
    </div>

    <div v-if="!disabled && showDropdown" class="tag-selector__dropdown">
      <input
        v-model="searchQuery"
        class="tag-selector__search"
        :placeholder="locale === 'zh-CN' ? '搜索标签…' : 'Search tags…'"
        @click.stop
      />
      <div class="tag-selector__list">
        <div
          v-for="tag in availableTags"
          :key="tag.id"
          class="tag-selector__item"
          :class="{ 'tag-selector__item--selected': selectedIds.has(tag.id) }"
          @click="toggleTag({ id: tag.id, name: tag.name, color: tag.color })"
        >
          <span
            class="tag-dot"
            :style="{ background: tag.color }"
          ></span>
          <span class="tag-name">{{ tag.name }}</span>
          <span v-if="selectedIds.has(tag.id)" class="check-mark">✓</span>
        </div>
        <div v-if="availableTags.length === 0" class="tag-selector__empty">
          No tags found
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.tag-selector {
  position: relative;
  margin-bottom: 16px;
}

.selector-label {
  display: block;
  font-size: 11px;
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 6px;
}

.tag-selector__input {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 10px;
  background: var(--input-bg);
  border: 1px solid var(--input-border);
  border-radius: var(--radius-sm);
  cursor: pointer;
  min-height: 36px;
  gap: 6px;
  transition: border-color var(--transition-fast);
}

.tag-selector__input:hover {
  border-color: var(--border-accent);
}

.tag-selector__input--disabled {
  opacity: 0.7;
  cursor: default;
}

.tag-selector__input--disabled:hover {
  border-color: var(--input-border);
}

.tag-selector__placeholder {
  color: var(--text-muted);
  font-size: var(--fs-sm);
}

.tag-selector__pills {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.tag-pill {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 2px 7px;
  border-radius: var(--radius-full);
  font-size: 11px;
  font-weight: 500;
  border: 1px solid;
}

.tag-pill__remove {
  font-size: 13px;
  line-height: 1;
  opacity: 0.7;
  cursor: pointer;
}

.tag-pill__remove:hover {
  opacity: 1;
}

.tag-selector__arrow {
  font-size: 10px;
  color: var(--text-muted);
  transition: transform var(--transition-fast);
}

.tag-selector__arrow--open {
  transform: rotate(180deg);
}

.tag-selector__dropdown {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  z-index: 50;
  margin-top: 4px;
  background: var(--card-bg);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-sm);
  box-shadow: var(--shadow-lg);
  max-height: 220px;
  display: flex;
  flex-direction: column;
}

.tag-selector__search {
  padding: 8px 10px;
  border: none;
  border-bottom: 1px solid var(--border-subtle);
  background: transparent;
  color: var(--text-primary);
  font-size: var(--fs-sm);
  font-family: inherit;
  outline: none;
}

.tag-selector__list {
  overflow-y: auto;
  flex: 1;
  padding: 4px;
}

.tag-selector__item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 7px 8px;
  border-radius: var(--radius-xs);
  cursor: pointer;
  font-size: var(--fs-sm);
  color: var(--text-primary);
  transition: background var(--transition-fast);
}

.tag-selector__item:hover {
  background: var(--bg-hover);
}

.tag-selector__item--selected {
  background: var(--bg-active);
}

.tag-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.tag-name {
  flex: 1;
}

.check-mark {
  font-size: 12px;
  color: var(--accent);
  font-weight: 700;
}

.tag-selector__empty {
  padding: 16px;
  text-align: center;
  color: var(--text-muted);
  font-size: var(--fs-sm);
}
</style>
