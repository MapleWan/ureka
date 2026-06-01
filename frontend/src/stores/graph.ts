import { defineStore } from "pinia";
import { ref } from "vue";
import api from "@/utils/api";
import type { GraphNode, GraphEdge, GraphData } from "@/types";

export const useGraphStore = defineStore("graph", () => {
  const nodes = ref<GraphNode[]>([]);
  const edges = ref<GraphEdge[]>([]);
  const loading = ref(false);
  const selectedNodeId = ref<string | null>(null);
  const filterMode = ref<"all" | "active" | "archived">("all");
  const depthLimit = ref(3);

  async function fetchGraphData() {
    loading.value = true;
    try {
      const data = await api.get<GraphData>("/graph");
      nodes.value = data.nodes;
      edges.value = data.edges;
    } catch {
      nodes.value = [];
      edges.value = [];
    } finally {
      loading.value = false;
    }
  }

  function selectNode(nodeId: string | null) {
    selectedNodeId.value = nodeId;
  }

  function setFilter(mode: "all" | "active" | "archived") {
    filterMode.value = mode;
  }

  function setDepthLimit(depth: number) {
    depthLimit.value = depth;
  }

  return {
    nodes,
    edges,
    loading,
    selectedNodeId,
    filterMode,
    depthLimit,
    fetchGraphData,
    selectNode,
    setFilter,
    setDepthLimit,
  };
});
