/* ===== Discovery Wall Page ===== */
function renderDiscoveryPage() {
  const data = Store.get('discoverItems') || generateDiscovery();

  return `
    <div class="discovery-section">
      <div class="discovery-section-title">
        ${Icons.sparkles}
        <span>今日重发现</span>
      </div>
      <p class="discovery-section-desc">
        AI 根据时间衰减和语义相关性，为你挑选了这些可能被遗忘的笔记
      </p>
      <div class="rediscover-grid">
        ${data.rediscover.map(item => `
          <div class="card rediscover-card clickable" onclick="Router.navigate('editor/${item.note.id}')">
            <div class="rediscover-date">${formatDate(item.date)}</div>
            <div class="rediscover-title">${escapeHtml(item.note.title)}</div>
            <div class="rediscover-reason">${Icons.lightbulb} ${item.reason}</div>
            <div class="rediscover-tag">
              ${item.note.tags.map(t => `#${t}`).join(' ')}
            </div>
          </div>
        `).join('')}
      </div>
    </div>

    <div class="discovery-section">
      <div class="discovery-section-title">
        ${Icons.zap}
        <span>灵感共振</span>
      </div>
      <p style="color:var(--text-muted);font-size:var(--fs-sm);margin-bottom:16px;margin-top:-12px;">
        语义向量匹配发现的跨领域笔记关联
      </p>
      ${data.resonate.map(r => `
        <div style="background:var(--bg-surface);border:1px solid var(--border-subtle);border-radius:var(--radius-lg);padding:20px;margin-bottom:16px;">
          <div style="font-weight:600;margin-bottom:12px;">
            <span style="color:var(--accent);">${escapeHtml(r.source.title)}</span>
            <span style="color:var(--text-muted);margin:0 8px;">→ 共振强度 ${(r.score * 100).toFixed(0)}%</span>
          </div>
          <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:8px;">
            ${r.related.map(rn => `
              <div class="card note-card clickable" style="padding:12px;" onclick="Router.navigate('editor/${rn.id}')">
                <div style="font-weight:500;font-size:var(--fs-sm);">${escapeHtml(rn.title)}</div>
                <div class="note-card-tags" style="margin-top:6px;">
                  ${rn.tags.map(t => `<span class="tag" style="background:${hexToRgba(getTagColor(t),0.15)};color:${getTagColor(t)};font-size:10px;">${t}</span>`).join('')}
                </div>
              </div>
            `).join('')}
          </div>
        </div>
      `).join('')}
    </div>

    <div class="discovery-section">
      <div class="discovery-section-title">
        ${Icons.shuffle}
        <span>随机邂逅</span>
      </div>
      <div class="card serendipity-card" onclick="refreshSerendipity()">
        ${Icons.star}
        <h3>${escapeHtml(data.serendipity.title)}</h3>
        <p>${escapeHtml(data.serendipity.excerpt.substring(0, 80))}...</p>
        <p style="color:var(--accent);font-size:var(--fs-xs);margin-top:8px;font-weight:500;">上次查看：${formatDate(data.serendipity.lastViewedAt)} — 点击发现新笔记</p>
      </div>
    </div>
  `;
}

function refreshSerendipity() {
  const idx = Math.floor(Math.random() * MOCK_NOTES.length);
  const data = Store.get('discoverItems');
  data.serendipity = MOCK_NOTES[idx];
  Store.set('discoverItems', data);
  renderPage();
  showToast('为你找到一篇被遗忘的笔记', 'success');
}
