import { defineStore } from "pinia";
import { ref } from "vue";
import api from "@/utils/api";
import type { RediscoverItem, ResonateItem, RandomEncounterItem } from "@/types";

export const useDiscoveryStore = defineStore("discovery", () => {
  const rediscoverItems = ref<RediscoverItem[]>([]);
  const resonateItems = ref<ResonateItem[]>([]);
  const randomEncounter = ref<RandomEncounterItem | null>(null);
  const loading = ref(false);
  const lastFetchTime = ref(0);
  const CACHE_TTL = 5 * 60 * 1000; // 5 分钟缓存

  async function fetchRediscover() {
    try {
      const data = await api.get<{ items: RediscoverItem[]; total: number }>(
        "/discovery/rediscover"
      );
      rediscoverItems.value = data.items;
    } catch {
      rediscoverItems.value = [];
    }
  }

  async function fetchResonate(noteId: string) {
    try {
      const data = await api.get<{ items: ResonateItem[]; total: number }>(
        `/discovery/resonate?note_id=${noteId}&top_k=5`
      );
      resonateItems.value = data.items;
    } catch {
      resonateItems.value = [];
    }
  }

  async function fetchRandomEncounter(count = 1, exclude?: string[]) {
    try {
      let url = `/discovery/random?count=${count}`;
      if (exclude && exclude.length > 0) {
        url += `&exclude=${exclude.join(",")}`;
      }
      const data = await api.get<{ items: RandomEncounterItem[]; total: number }>(url);
      randomEncounter.value = data.items[0] || null;
      return data.items;
    } catch {
      randomEncounter.value = null;
      return [];
    }
  }

  async function fetchAll() {
    const now = Date.now();
    if (now - lastFetchTime.value < CACHE_TTL && rediscoverItems.value.length > 0) {
      return;
    }
    loading.value = true;
    try {
      await Promise.all([
        fetchRediscover(),
        fetchRandomEncounter(),
      ]);
      lastFetchTime.value = now;
    } finally {
      loading.value = false;
    }
  }

  return {
    rediscoverItems,
    resonateItems,
    randomEncounter,
    loading,
    fetchRediscover,
    fetchResonate,
    fetchRandomEncounter,
    fetchAll,
  };
});
