/* ===== Daily Note Page ===== */
function renderDailyPage() {
  const today = new Date();
  const dateStr = today.toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' });

  return `
    <div style="max-width:800px;">
      <div style="display:flex;align-items:center;gap:16px;margin-bottom:24px;">
        <button class="btn btn-sm btn-ghost" onclick="changeDailyDate(-1)">&larr;</button>
        <span style="font-size:var(--fs-xl);font-weight:600;">${dateStr}</span>
        <button class="btn btn-sm btn-ghost" onclick="changeDailyDate(1)">&rarr;</button>
        <button class="btn btn-sm btn-secondary" style="margin-left:auto;" onclick="Router.navigate('daily')">今天</button>
      </div>

      <div class="card" style="margin-bottom:16px;padding:16px;background:var(--accent-soft);border-color:var(--border-accent);">
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">
          ${Icons.sparkles}
          <span style="font-weight:600;font-size:var(--fs-sm);color:var(--accent);">AI 摘要</span>
        </div>
        <p style="font-size:var(--fs-sm);color:var(--text-secondary);line-height:1.6;">
          今天暂无 AI 摘要。写一些笔记后，AI 会自动为你总结当日要点。
        </p>
      </div>

      <div class="card" style="padding:0;overflow:hidden;">
        <div class="toolbar" style="border-radius:0;border-top:none;border-left:none;border-right:none;">
          <button class="toolbar-btn" title="标题">${Icons.heading}</button>
          <button class="toolbar-btn" title="粗体">${Icons.bold}</button>
          <button class="toolbar-btn" title="斜体">${Icons.italic}</button>
          <button class="toolbar-btn" title="代码">${Icons.code}</button>
          <div class="toolbar-separator"></div>
          <button class="toolbar-btn" title="链接">${Icons.link}</button>
          <button class="toolbar-btn" title="列表">${Icons.list}</button>
          <div style="margin-left:auto;display:flex;align-items:center;gap:4px;">
            <span style="font-size:var(--fs-xs);color:var(--text-muted);">心情：</span>
            <select class="select" style="font-size:var(--fs-xs);padding:4px 8px;">
              <option>😊 开心</option>
              <option>😐 平静</option>
              <option>😤 焦虑</option>
              <option>💪 充实</option>
              <option>😴 疲惫</option>
            </select>
          </div>
        </div>
        <textarea class="editor-textarea" placeholder="今天发生了什么？学到了什么？... 记录下来吧" style="min-height:420px;border:none;font-family:var(--font-sans);"></textarea>
      </div>

      <div style="display:flex;gap:8px;margin-top:16px;justify-content:flex-end;">
        <button class="btn btn-secondary" onclick="showToast('已保存草稿','success')">${Icons.save} 保存</button>
      </div>
    </div>
  `;
}

function changeDailyDate(delta) {
  // Simple mock - just update the date display
  const now = new Date();
  now.setDate(now.getDate() + delta);
  // In a real app this would navigate to /daily/date
  renderPage();
}
