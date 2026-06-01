<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useCategoriesStore } from "@/stores/categories";
import { useLanguage } from "@/composables/useLanguage";

const props = defineProps<{
  modelValue: string | null;
  disabled?: boolean;
}>();

const emit = defineEmits<{
  (e: "update:modelValue", value: string | null): void;
}>();

const categoriesStore = useCategoriesStore();
const { t, locale } = useLanguage();
const showDropdown = ref(false);

onMounted(() => {
  categoriesStore.fetchCategories();
});

const selectedLabel = computed(() => {
  if (!props.modelValue) return null;
  const find = (items: any[]): string | null => {
    for (const item of items) {
      if (item.id === props.modelValue) return item.name;
      if (item.children?.length) {
        const found = find(item.children);
        if (found) return found;
      }
    }
    return null;
  };
  return find(categoriesStore.categories);
});

interface FlatItem {
  id: string;
  name: string;
  depth: number;
}

const flatItems = computed<FlatItem[]>(() => {
  const result: FlatItem[] = [];
  const walk = (items: any[], depth: number) => {
    for (const item of items) {
      result.push({ id: item.id, name: item.name, depth });
      if (item.children?.length) {
        walk(item.children, depth + 1);
      }
    }
  };
  walk(categoriesStore.categories, 0);
  return result;
});

function select(id: string | null) {
  emit("update:modelValue", id);
  showDropdown.value = false;
}
</script>

<template>
  <div class="cat-selector">
    <label class="selector-label">{{ t("category.title") }}</label>
    <div
      class="cat-selector__input"
      :class="{ 'cat-selector__input--disabled': disabled }"
      @click="!disabled && (showDropdown = !showDropdown)"
    >
      <span v-if="selectedLabel" class="cat-selector__value">{{ selectedLabel }}</span>
      <span v-else class="cat-selector__placeholder">{{ disabled ? (locale === 'zh-CN' ? '无分类' : 'No category') : (locale === 'zh-CN' ? '选择分类…' : 'Select category…') }}</span>
      <span v-if="!disabled" class="cat-selector__arrow" :class="{ 'cat-selector__arrow--open': showDropdown }">▾</span>
    </div>

    <div v-if="!disabled && showDropdown" class="cat-selector__dropdown">
      <div
        class="cat-selector__item"
        :class="{ 'cat-selector__item--selected': modelValue === null }"
        @click="select(null)"
      >
        <span class="cat-name" style="font-style: italic; color: var(--text-muted)">None</span>
      </div>
      <div
        v-for="item in flatItems"
        :key="item.id"
        class="cat-selector__item"
        :class="{ 'cat-selector__item--selected': item.id === modelValue }"
        :style="{ paddingLeft: 8 + item.depth * 16 + 'px' }"
        @click="select(item.id)"
      >
        <span class="cat-name">{{ item.depth > 0 ? '└ ' : '' }}{{ item.name }}</span>
        <span v-if="item.id === modelValue" class="check-mark">✓</span>
      </div>
      <div v-if="flatItems.length === 0" class="cat-selector__empty">
        No categories yet
      </div>
    </div>
  </div>
</template>

<style scoped>
.cat-selector {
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

.cat-selector__input {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 10px;
  background: var(--input-bg);
  border: 1px solid var(--input-border);
  border-radius: var(--radius-sm);
  cursor: pointer;
  min-height: 36px;
  transition: border-color var(--transition-fast);
}

.cat-selector__input:hover {
  border-color: var(--border-accent);
}

.cat-selector__input--disabled {
  opacity: 0.7;
  cursor: default;
}

.cat-selector__input--disabled:hover {
  border-color: var(--input-border);
}

.cat-selector__value {
  color: var(--text-primary);
  font-size: var(--fs-sm);
  font-weight: 500;
}

.cat-selector__placeholder {
  color: var(--text-muted);
  font-size: var(--fs-sm);
}

.cat-selector__arrow {
  font-size: 10px;
  color: var(--text-muted);
  transition: transform var(--transition-fast);
}

.cat-selector__arrow--open {
  transform: rotate(180deg);
}

.cat-selector__dropdown {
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
  max-height: 240px;
  overflow-y: auto;
  padding: 4px;
}

.cat-selector__item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 7px 8px;
  border-radius: var(--radius-xs);
  cursor: pointer;
  font-size: var(--fs-sm);
  color: var(--text-primary);
  transition: background var(--transition-fast);
}

.cat-selector__item:hover {
  background: var(--bg-hover);
}

.cat-selector__item--selected {
  background: var(--bg-active);
}

.cat-name {
  flex: 1;
}

.check-mark {
  font-size: 12px;
  color: var(--accent);
  font-weight: 700;
  margin-left: 8px;
}

.cat-selector__empty {
  padding: 16px;
  text-align: center;
  color: var(--text-muted);
  font-size: var(--fs-sm);
}
</style>
