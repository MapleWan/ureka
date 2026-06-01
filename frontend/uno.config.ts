import { defineConfig, presetUno } from "unocss";

export default defineConfig({
  presets: [presetUno()],

  theme: {
    colors: {
      // Text colors
      "text-primary": "var(--text-primary)",
      "text-secondary": "var(--text-secondary)",
      "text-muted": "var(--text-muted)",
      "text-inverse": "var(--text-inverse)",

      // Accent
      accent: "var(--accent)",
      "accent-hover": "var(--accent-hover)",
      "accent-active": "var(--accent-active)",
      "accent-soft": "var(--accent-soft)",

      // Backgrounds
      "bg-root": "var(--bg-root)",
      "bg-surface": "var(--bg-surface)",
      "bg-secondary": "var(--bg-secondary)",
      "bg-hover": "var(--bg-hover)",
      "bg-active": "var(--bg-active)",
      "bg-card": "var(--card-bg)",
      "bg-sidebar": "var(--sidebar-bg)",
      "bg-header": "var(--header-bg)",
      "bg-input": "var(--input-bg)",

      // Borders
      "border-default": "var(--border-default)",
      "border-subtle": "var(--border-subtle)",
      "border-accent": "var(--border-accent)",
      "border-sidebar": "var(--sidebar-border)",
      "border-header": "var(--header-border)",
      "border-input": "var(--input-border)",

      // Semantic
      success: "var(--success)",
      warning: "var(--warning)",
      error: "var(--error)",

      // Tags
      "tag-bg": "var(--tag-bg)",
      "tag-text": "var(--tag-text)",
      "tag-ai-bg": "var(--tag-ai-bg)",
      "tag-ai-text": "var(--tag-ai-text)",

      // Misc
      overlay: "var(--overlay-bg)",
    },

    boxShadow: {
      sm: "var(--shadow-sm)",
      md: "var(--shadow-md)",
      lg: "var(--shadow-lg)",
      ring: "var(--shadow-ring)",
      focus: "var(--focus-ring)",
    },

    borderRadius: {
      xs: "var(--radius-xs)",
      sm: "var(--radius-sm)",
      md: "var(--radius-md)",
      lg: "var(--radius-lg)",
      xl: "var(--radius-xl)",
      full: "var(--radius-full)",
    },

    transitionProperty: {
      fast: "var(--transition-fast)",
      base: "var(--transition-base)",
      slow: "var(--transition-slow)",
    },
  },

  shortcuts: {
    // ── 按钮系 ──
    "btn-primary":
      "bg-accent text-white rounded-sm px-4 py-2 font-500 text-15px leading-normal hover:brightness-110 cursor-pointer transition-base",
    "btn-secondary":
      "bg-bg-hover text-text-primary rounded-sm px-4 py-2 font-500 text-15px leading-normal border-1 border-border-default cursor-pointer transition-base",
    "btn-ghost":
      "bg-transparent text-text-secondary rounded-sm px-3 py-2 font-500 text-15px leading-normal hover:bg-bg-hover cursor-pointer transition-base",
    "btn-new":
      "inline-flex items-center gap-1.5 px-4 py-2 bg-accent text-white rounded-sm font-600 text-sm transition-base hover:bg-accent-hover cursor-pointer border-none",
    "btn-icon":
      "flex items-center justify-center w-9 h-9 rounded-sm text-text-secondary transition-fast cursor-pointer text-16px hover:bg-bg-hover hover:text-text-primary bg-transparent border-none",

    // ── 输入框系 ──
    "input-base":
      "w-full px-3 py-2 bg-bg-hover border-1 border-border-subtle rounded-sm text-text-primary text-14px font-400 outline-none transition-fast focus:border-accent focus:shadow-focus",
    "input-search":
      "w-full pl-9 pr-3 py-2 bg-bg-hover border-1 border-border-subtle rounded-sm text-text-primary text-14px font-400 outline-none transition-fast focus:border-accent focus:shadow-focus",

    // ── 卡片系 ──
    "card-surface": "bg-bg-card rounded-lg shadow-md",

    // ── 布局系 ──
    "app-shell": "flex h-screen w-screen overflow-hidden",

    // ── 标签系 ──
    "tag-pill":
      "inline-flex items-center px-2.5 py-0.5 rounded-full text-12px font-500 bg-tag-bg text-tag-text",
    "tag-ai":
      "inline-flex items-center px-2.5 py-0.5 rounded-full text-12px font-500 bg-tag-ai-bg text-tag-ai-text",

    // ── 导航系 ──
    "nav-item":
      "flex items-center gap-2.5 px-3 py-2 rounded-sm text-text-secondary text-14px font-500 cursor-pointer hover:bg-bg-hover hover:text-text-primary transition-fast",
    "nav-item-active":
      "nav-item bg-bg-active text-accent font-600",

    // ── 筛选器系 ──
    "filter-group":
      "flex gap-0.5 bg-bg-hover rounded-sm p-0.5",
    "filter-btn":
      "px-3.5 py-1.25 border-none bg-transparent text-text-secondary text-sm font-500 rounded-xs cursor-pointer transition-fast",
    "filter-btn-active":
      "filter-btn bg-bg-card text-text-primary shadow-sm",

    // ── 选择器系 ──
    "select-base":
      "px-3 py-1.5 bg-bg-input border-1 border-border-input rounded-sm text-text-secondary text-sm cursor-pointer outline-none font-inherit focus:border-accent",
  },

  preflights: [],
});
