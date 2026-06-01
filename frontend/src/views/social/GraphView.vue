<script setup lang="ts">
import { ref, onMounted, watch, onUnmounted } from "vue";
import { useRouter } from "vue-router";
import { useGraphStore } from "@/stores/graph";
import * as d3 from "d3";

const router = useRouter();
const store = useGraphStore();
const svgRef = ref<SVGSVGElement | null>(null);
const containerRef = ref<HTMLElement | null>(null);

let simulation: d3.Simulation<d3.SimulationNodeDatum, undefined> | null = null;
let svg: d3.Selection<SVGSVGElement, unknown, null, undefined> | null = null;

function initGraph() {
  if (!svgRef.value || !containerRef.value) return;

  const container = containerRef.value;
  const width = container.clientWidth;
  const height = container.clientHeight;

  // Clear previous
  d3.select(svgRef.value).selectAll("*").remove();

  svg = d3.select(svgRef.value)
    .attr("width", width)
    .attr("height", height);

  // Filter nodes
  let filteredNodes = store.nodes;
  if (store.filterMode === "active") {
    filteredNodes = store.nodes.filter((n) => !n.is_archived);
  } else if (store.filterMode === "archived") {
    filteredNodes = store.nodes.filter((n) => n.is_archived);
  }

  const nodeIds = new Set(filteredNodes.map((n) => n.note_id));
  const filteredEdges = store.edges.filter(
    (e) => nodeIds.has(e.source) && nodeIds.has(e.target)
  );

  // Prepare data
  const nodes: (d3.SimulationNodeDatum & { id: string; title: string; isArchived: boolean; degree: number })[] =
    filteredNodes.map((n) => ({
      id: n.note_id,
      title: n.title,
      isArchived: n.is_archived,
      degree: n.degree,
      x: width / 2 + (Math.random() - 0.5) * 100,
      y: height / 2 + (Math.random() - 0.5) * 100,
    }));

  const links = filteredEdges.map((e) => ({
    source: e.source,
    target: e.target,
    type: e.type,
    weight: e.weight,
  }));

  // Zoom
  const g = svg.append("g");
  svg.call(
    d3.zoom<SVGSVGElement, unknown>()
      .scaleExtent([0.1, 3])
      .on("zoom", (event) => {
        g.attr("transform", event.transform);
      })
  );

  // Draw links
  const linkGroup = g.append("g").attr("class", "links");
  linkGroup
    .selectAll("line")
    .data(links)
    .join("line")
    .attr("stroke", (d) => d.type === "semantic" ? "var(--color-amber-400)" : "var(--border-color)")
    .attr("stroke-width", (d) => Math.max(1, d.weight * 2))
    .attr("stroke-dasharray", (d) => d.type === "semantic" ? "6,4" : "none")
    .attr("opacity", 0.6);

  // Draw nodes
  const nodeGroup = g.append("g").attr("class", "nodes");
  const nodeSelection = nodeGroup
    .selectAll("circle")
    .data(nodes)
    .join("circle")
    .attr("r", (d) => 6 + d.degree * 2)
    .attr("fill", (d) => d.isArchived ? "var(--text-muted)" : "var(--color-primary)")
    .attr("stroke", "var(--bg-primary)")
    .attr("stroke-width", 2)
    .attr("cursor", "pointer")
    .on("click", (_event, d) => {
      router.push(`/notes/${d.id}`);
    })
    .on("mouseenter", function (_event, d) {
      d3.select(this)
        .transition()
        .duration(200)
        .attr("r", (d.degree + 4) * 2);

      // Tooltip
      const tooltip = g.append("g").attr("class", "tooltip");
      tooltip
        .append("rect")
        .attr("x", (d as any).x + 15)
        .attr("y", (d as any).y - 20)
        .attr("rx", 6)
        .attr("fill", "var(--bg-surface)")
        .attr("stroke", "var(--border-color)")
        .attr("width", 180)
        .attr("height", 40);

      tooltip
        .append("text")
        .attr("x", (d as any).x + 25)
        .attr("y", (d as any).y)
        .attr("fill", "var(--text-primary)")
        .attr("font-size", "12px")
        .text(d.title.slice(0, 20));
    })
    .on("mouseleave", function () {
      d3.select(this)
        .transition()
        .duration(200)
        .attr("r", (d: any) => 6 + d.degree * 2);
      g.selectAll(".tooltip").remove();
    })
    .call(
      d3.drag<any, any>()
        .on("start", (event, d) => {
          if (!event.active) simulation?.alphaTarget(0.3).restart();
          d.fx = d.x;
          d.fy = d.y;
        })
        .on("drag", (event, d) => {
          d.fx = event.x;
          d.fy = event.y;
        })
        .on("end", (event, d) => {
          if (!event.active) simulation?.alphaTarget(0);
          d.fx = null;
          d.fy = null;
        })
    );

  // Labels
  const labelGroup = g.append("g").attr("class", "labels");
  labelGroup
    .selectAll("text")
    .data(nodes)
    .join("text")
    .text((d) => d.title.slice(0, 12))
    .attr("x", (d) => (d as any).x + 10)
    .attr("y", (d) => (d as any).y + 4)
    .attr("fill", "var(--text-secondary)")
    .attr("font-size", "10px")
    .attr("pointer-events", "none");

  // Force simulation
  simulation = d3
    .forceSimulation(nodes)
    .force(
      "link",
      d3
        .forceLink(links)
        .id((d: any) => d.id)
        .distance(100)
    )
    .force("charge", d3.forceManyBody().strength(-200))
    .force("center", d3.forceCenter(width / 2, height / 2))
    .force("collision", d3.forceCollide().radius(20))
    .on("tick", () => {
      linkGroup
        .selectAll("line")
        .attr("x1", (d: any) => d.source.x)
        .attr("y1", (d: any) => d.source.y)
        .attr("x2", (d: any) => d.target.x)
        .attr("y2", (d: any) => d.target.y);

      nodeSelection
        .attr("cx", (d: any) => d.x)
        .attr("cy", (d: any) => d.y);

      labelGroup
        .selectAll("text")
        .attr("x", (d: any) => d.x + 10)
        .attr("y", (d: any) => d.y + 4);
    });
}

function handleReset() {
  initGraph();
}

onMounted(async () => {
  await store.fetchGraphData();
  if (store.nodes.length > 0) {
    initGraph();
  }
});

watch(() => store.filterMode, () => {
  if (store.nodes.length > 0) initGraph();
});

onUnmounted(() => {
  if (simulation) simulation.stop();
});
</script>

<template>
  <div class="graph-view">
    <!-- Toolbar -->
    <div class="graph-toolbar">
      <div class="toolbar-left">
        <button class="btn-icon" @click="handleReset" title="重置视图">🔄</button>
        <select
          v-model="store.filterMode"
          class="filter-select select-base"
        >
          <option value="all">全部笔记</option>
          <option value="active">仅活跃</option>
          <option value="archived">仅归档</option>
        </select>
      </div>
      <div class="toolbar-right">
        <!-- Legend -->
        <div class="legend">
          <span class="legend-item">
            <span class="legend-line" />
            显式链接
          </span>
          <span class="legend-item">
            <span class="legend-line dashed" />
            AI 推荐
          </span>
          <span class="legend-item">
            <span class="legend-node active" />
            活跃
          </span>
          <span class="legend-item">
            <span class="legend-node archived" />
            归档
          </span>
        </div>
      </div>
    </div>

    <!-- Graph canvas -->
    <div v-if="store.loading" class="graph-loading">
      <p>加载图谱数据...</p>
    </div>

    <div
      v-else-if="store.nodes.length < 2"
      class="graph-empty"
    >
      <div class="empty-icon">🕸️</div>
      <h2>知识图谱</h2>
      <p>创建更多笔记并添加 [[链接]] 后，知识图谱会在这里展现</p>
    </div>

    <div v-else ref="containerRef" class="graph-canvas">
      <svg ref="svgRef" />
    </div>
  </div>
</template>

<style scoped>
.graph-view {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 56px);
  overflow: hidden;
}

.graph-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 20px;
  border-bottom: 1px solid var(--border-color);
  background: var(--bg-surface);
  flex-shrink: 0;
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.filter-select {
  padding: 6px 12px;
  font-size: var(--fs-sm);
}

.legend {
  display: flex;
  align-items: center;
  gap: 16px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: var(--fs-xs);
  color: var(--text-muted);
}

.legend-line {
  width: 20px;
  height: 2px;
  background: var(--border-color);
}

.legend-line.dashed {
  background: none;
  border-top: 2px dashed var(--color-amber-400);
  width: 20px;
}

.legend-node {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.legend-node.active {
  background: var(--color-primary);
}

.legend-node.archived {
  background: var(--text-muted);
}

.graph-canvas {
  flex: 1;
  overflow: hidden;
  position: relative;
}

.graph-canvas svg {
  width: 100%;
  height: 100%;
}

.graph-loading,
.graph-empty {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  color: var(--text-muted);
}

.empty-icon {
  font-size: 48px;
}

.graph-empty h2 {
  font-size: var(--fs-2xl);
  color: var(--text-primary);
  margin: 0;
}
</style>
