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
    // Button variants
    "btn-primary":
      "bg-accent text-white rounded-sm px-4 py-2 font-500 text-15px leading-normal hover:brightness-110",
    "btn-secondary":
      "bg-bg-hover text-text-primary rounded-sm px-4 py-2 font-500 text-15px leading-normal border-1 border-border-default",
    "btn-ghost":
      "bg-transparent text-text-secondary rounded-sm px-3 py-2 font-500 text-15px leading-normal hover:bg-bg-hover",

    // Card
    "card-surface": "bg-bg-card rounded-lg shadow-md",

    // Layout (use raw CSS values for custom dimensions)
    "app-shell": "flex h-screen w-screen overflow-hidden",

    // Tag
    "tag-pill":
      "inline-flex items-center px-2.5 py-0.5 rounded-full text-12px font-500 bg-tag-bg text-tag-text",
    "tag-ai":
      "inline-flex items-center px-2.5 py-0.5 rounded-full text-12px font-500 bg-tag-ai-bg text-tag-ai-text",

    // Nav
    "nav-item":
      "flex items-center gap-2.5 px-3 py-2 rounded-sm text-text-secondary text-14px font-500 cursor-pointer hover:bg-bg-hover hover:text-text-primary",
    "nav-item-active":
      "nav-item bg-bg-active text-accent font-600",
  },

  preflights: [],
});
