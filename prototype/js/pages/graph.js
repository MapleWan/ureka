/* ===== Graph View Page ===== */
function renderGraphPage() {
  return `
    <div class="graph-container" id="graph-container">
      <canvas id="graph-canvas" class="graph-canvas"></canvas>
      <div class="graph-controls">
        <button class="header-btn" onclick="zoomGraph(1.2)" title="放大">+</button>
        <button class="header-btn" onclick="zoomGraph(0.8)" title="缩小">-</button>
        <button class="header-btn" onclick="resetGraph()" title="重置">
          <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/></svg>
        </button>
      </div>
      <div class="graph-legend">
        <div class="legend-item"><span class="legend-dot" style="background:var(--accent)"></span>当前笔记</div>
        <div class="legend-item"><span class="legend-dot" style="background:var(--cta)"></span>关联笔记</div>
        <div class="legend-item"><span class="legend-dot" style="background:var(--text-muted)"></span>标签</div>
      </div>
    </div>
  `;
}

/* Canvas-based Graph Visualization */
let graphScale = 1;
let graphOffsetX = 0, graphOffsetY = 0;
let graphNodes = [];
let isDraggingGraph = false, dragStartX, dragStartY;

function initGraph() {
  const container = document.getElementById('graph-container');
  const canvas = document.getElementById('graph-canvas');
  if (!container || !canvas) return;

  const dpr = window.devicePixelRatio || 1;
  const rect = container.getBoundingClientRect();
  canvas.width = rect.width * dpr;
  canvas.height = rect.height * dpr;
  canvas.style.width = rect.width + 'px';
  canvas.style.height = rect.height + 'px';
  const ctx = canvas.getContext('2d');
  ctx.scale(dpr, dpr);

  // Build graph data from mock notes
  graphNodes = buildGraphData(MOCK_NOTES);
  graphOffsetX = rect.width / 2;
  graphOffsetY = rect.height / 2;

  drawGraph(ctx, rect.width, rect.height);

  // Zoom with scroll
  canvas.onwheel = (e) => {
    e.preventDefault();
    const factor = e.deltaY < 0 ? 1.1 : 0.9;
    const mx = e.offsetX, my = e.offsetY;
    graphOffsetX = mx - (mx - graphOffsetX) * factor;
    graphOffsetY = my - (my - graphOffsetY) * factor;
    graphScale *= factor;
    graphScale = Math.max(0.2, Math.min(3, graphScale));
    drawGraph(ctx, rect.width, rect.height);
  };

  // Pan
  canvas.onmousedown = (e) => {
    isDraggingGraph = true;
    dragStartX = e.offsetX - graphOffsetX;
    dragStartY = e.offsetY - graphOffsetY;
  };
  canvas.onmousemove = (e) => {
    if (!isDraggingGraph) return;
    graphOffsetX = e.offsetX - dragStartX;
    graphOffsetY = e.offsetY - dragStartY;
    drawGraph(ctx, rect.width, rect.height);
  };
  canvas.onmouseup = () => { isDraggingGraph = false; };
  canvas.onmouseleave = () => { isDraggingGraph = false; };

  window.addEventListener('resize', () => {
    const r = container.getBoundingClientRect();
    canvas.width = r.width * dpr;
    canvas.height = r.height * dpr;
    canvas.style.width = r.width + 'px';
    canvas.style.height = r.height + 'px';
    ctx.scale(dpr, dpr);
    drawGraph(ctx, r.width, r.height);
  });
}

function getGraphColors() {
  const style = getComputedStyle(document.documentElement);
  return {
    accent: style.getPropertyValue('--accent').trim(),
    textMuted: style.getPropertyValue('--text-muted').trim(),
    textPrimary: style.getPropertyValue('--text-primary').trim(),
    bgPrimary: style.getPropertyValue('--bg-primary').trim(),
    bgSurface: style.getPropertyValue('--bg-surface').trim(),
    borderSubtle: style.getPropertyValue('--border-subtle').trim(),
  };
}

function buildGraphData(notes) {
  const colors = getGraphColors();
  const nodes = [];
  const tagNodes = {};
  const centerX = 0, centerY = 0;

  // Note nodes
  notes.forEach((note, i) => {
    const angle = (i / notes.length) * Math.PI * 2;
    const radius = 180;
    nodes.push({
      id: note.id,
      type: 'note',
      label: note.title.substring(0, 12),
      x: centerX + Math.cos(angle) * radius + (Math.random() - 0.5) * 40,
      y: centerY + Math.sin(angle) * radius + (Math.random() - 0.5) * 40,
      color: colors.accent,
      radius: 18 + note.wordCount / 500,
    });

    note.tags.forEach(tag => {
      if (!tagNodes[tag]) {
        tagNodes[tag] = {
          id: 'tag-' + tag,
          type: 'tag',
          label: tag,
          x: centerX + (Math.random() - 0.5) * 320,
          y: centerY + (Math.random() - 0.5) * 320,
          color: colors.textMuted,
          radius: 8,
          notes: [],
        };
      }
      tagNodes[tag].notes.push(note.id);
    });
  });

  nodes.push(...Object.values(tagNodes));

  const edges = [];
  Object.values(tagNodes).forEach(tagNode => {
    tagNode.notes.forEach(noteId => {
      edges.push({ source: noteId, target: tagNode.id });
    });
  });

  for (let i = 0; i < notes.length; i++) {
    for (let j = i + 1; j < notes.length; j++) {
      const common = notes[i].tags.filter(t => notes[j].tags.includes(t));
      if (common.length > 0) {
        edges.push({ source: notes[i].id, target: notes[j].id, strength: common.length });
      }
    }
  }

  return { nodes, edges };
}

function drawGraph(ctx, w, h) {
  const c = getGraphColors();
  ctx.clearRect(0, 0, w, h);

  // Grid
  ctx.strokeStyle = c.borderSubtle;
  ctx.lineWidth = 0.5;
  const gridSize = 50 * graphScale;
  const sx = graphOffsetX % gridSize, sy = graphOffsetY % gridSize;
  for (let x = sx; x < w; x += gridSize) {
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke();
  }
  for (let y = sy; y < h; y += gridSize) {
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke();
  }

  const gx = graphOffsetX, gy = graphOffsetY, gs = graphScale;

  // Edges
  const { nodes, edges } = graphNodes;
  const edgeColor = c.accent;
  edges.forEach(edge => {
    const src = nodes.find(n => n.id === edge.source);
    const tgt = nodes.find(n => n.id === edge.target);
    if (!src || !tgt) return;
    ctx.beginPath();
    ctx.moveTo(src.x * gs + gx, src.y * gs + gy);
    ctx.lineTo(tgt.x * gs + gx, tgt.y * gs + gy);
    ctx.strokeStyle = edgeColor + '22';
    ctx.lineWidth = (edge.strength || 1) * 0.8;
    ctx.stroke();
  });

  // Nodes
  nodes.forEach(node => {
    const x = node.x * gs + gx;
    const y = node.y * gs + gy;
    const r = Math.max(6, node.radius * gs);

    // Glow
    const glow = ctx.createRadialGradient(x, y, r * 0.5, x, y, r * 1.8);
    glow.addColorStop(0, node.color + '40');
    glow.addColorStop(1, 'transparent');
    ctx.fillStyle = glow;
    ctx.beginPath(); ctx.arc(x, y, r * 1.8, 0, Math.PI * 2); ctx.fill();

    // Circle
    ctx.fillStyle = node.type === 'note' ? c.bgSurface : c.bgPrimary;
    ctx.strokeStyle = node.color;
    ctx.lineWidth = node.type === 'note' ? 2 : 1;
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

    // Label
    if (node.type === 'note' || gs > 0.6) {
      ctx.fillStyle = c.textPrimary;
      ctx.font = `${Math.max(10, 11 * gs)}px Inter, sans-serif`;
      ctx.textAlign = 'center';
      ctx.fillText(node.label, x, y + r + Math.max(14, 16 * gs));
    }
  });
}

function zoomGraph(factor) {
  graphScale *= factor;
  graphScale = Math.max(0.2, Math.min(3, graphScale));
  const container = document.getElementById('graph-container');
  const canvas = document.getElementById('graph-canvas');
  if (!container || !canvas) return;
  const ctx = canvas.getContext('2d');
  drawGraph(ctx, container.getBoundingClientRect().width, container.getBoundingClientRect().height);
}

function resetGraph() {
  graphScale = 1;
  const container = document.getElementById('graph-container');
  if (!container) return;
  graphOffsetX = container.getBoundingClientRect().width / 2;
  graphOffsetY = container.getBoundingClientRect().height / 2;
  const canvas = document.getElementById('graph-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  drawGraph(ctx, container.getBoundingClientRect().width, container.getBoundingClientRect().height);
}
