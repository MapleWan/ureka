# Design System: ureka

> **Light Theme: Vercel** — black-white precision, shadow-as-border, Geist-inspired compression
> **Dark Theme: Linear** — near-black canvas, indigo accent, luminance-stacking elevation

## 1. Visual Theme & Atmosphere

ureka's dual-theme system combines two of the most disciplined design languages in modern product design:

**Light (Vercel-inspired):** A gallery-white canvas where every element earns its pixel. Near-black (`#171717`) text on pure white (`#ffffff`) creates stark, confident hierarchy. Borders are replaced by shadow technique (`0px 0px 0px 1px rgba(0,0,0,0.08)`), creating whisper-weight division. Aggressive negative letter-spacing at display sizes gives headlines a compressed, engineered feel.

**Dark (Linear-inspired):** A near-black void (`#08090a`) where content emerges through subtle luminance steps. Text gradation from `#f7f8f8` (primary) through `#d0d6e0` (body) to `#8a8f98` (muted) creates depth without color. Indigo-violet (`#5e6ad2`) is the sole chromatic accent — discovery moments flickering in darkness.

The "ureka" brand accent adapts per theme: a crisp **Develop Blue** (`#0a72ef`) in light mode for precision and clarity; a glowing **Linear Violet** (`#5e6ad2`) in dark mode for the spark of insight.

## 2. Color Palette & Roles

### Light Theme (Vercel)

| Token | Value | Role |
|-------|-------|------|
| **Foreground** | `#171717` | Primary text, headings, nav |
| **Secondary Text** | `#4d4d4d` | Body, descriptions |
| **Muted Text** | `#808080` | Placeholders, captions, disabled |
| **Page Background** | `#ffffff` | Root canvas |
| **Surface** | `#ffffff` | Cards, inputs, panels |
| **Subtle Surface** | `#fafafa` | Inner card glow, section tint |
| **Accent** | `#0a72ef` | Primary CTAs, links, discovery highlights |
| **Tag Bg** | `#ebf5ff` | Tag pill backgrounds |
| **Tag Text** | `#0068d6` | Tag pill text |
| **Border** | shadow-as-border `0px 0px 0px 1px rgba(0,0,0,0.08)` | Cards, inputs, dividers |
| **Hover Bg** | `rgba(0,0,0,0.04)` | Button hover, nav item hover |
| **Focus Ring** | `hsla(212, 100%, 48%, 1)` | Accessibility focus |

### Dark Theme (Linear)

| Token | Value | Role |
|-------|-------|------|
| **Foreground** | `#f7f8f8` | Primary text, headings |
| **Secondary Text** | `#d0d6e0` | Body, descriptions |
| **Muted Text** | `#8a8f98` | Placeholders, captions |
| **Subdued Text** | `#62666d` | Timestamps, metadata |
| **Page Background** | `#08090a` | Root canvas |
| **Panel Bg** | `#0f1011` | Sidebar, secondary surfaces |
| **Elevated Bg** | `#191a1b` | Cards, dropdowns, modals |
| **Accent** | `#5e6ad2` | Primary CTAs, links, discovery |
| **Accent Active** | `#7170ff` | Hover/active accent |
| **Tag Bg** | `rgba(255,255,255,0.05)` | Tag pill backgrounds |
| **Tag Text** | `#d0d6e0` | Tag pill text |
| **Border** | `1px solid rgba(255,255,255,0.08)` | Cards, inputs, dividers |
| **Border Subtle** | `1px solid rgba(255,255,255,0.05)` | Subtle divisions |
| **Hover Bg** | `rgba(255,255,255,0.04)` | Button hover, nav item hover |
| **Focus Ring** | `rgba(0,0,0,0.1) 0px 4px 12px` | Accessibility focus |

### Semantic (both themes)

| Token | Light | Dark |
|-------|-------|------|
| **Success** | `#16a34a` | `#10b981` |
| **Warning** | `#dd5b00` | `#fb923c` |
| **Error** | `#dc2626` | `#f87171` |

## 3. Typography Rules

### Font Family
- **Primary**: `Inter`, fallback: `-apple-system, system-ui, Segoe UI, sans-serif`
- **Mono**: `JetBrains Mono`, fallback: `Fira Code, monospace`

### Hierarchy

| Role | Size | Light Weight | Dark Weight | Line Height | Letter Spacing |
|------|------|-------------|-------------|-------------|----------------|
| Page Heading | 40px (2.5rem) | 600 | 510 | 1.00 | -0.96px |
| Section Title | 26px (1.63rem) | 600 | 510 | 1.20 | -0.625px |
| Card Title | 22px (1.38rem) | 600 | 510 | 1.27 | -0.25px |
| Note Title | 28px (1.75rem) | 600 | 510 | 1.30 | -0.5px |
| Body Large | 18px | 400 | 400 | 1.60 | normal |
| Body | 16px | 400 | 400 | 1.50 | normal |
| Body Medium | 16px | 500 | 510 | 1.50 | normal |
| Nav / Button | 15px | 500 | 510 | 1.33 | normal |
| Caption | 14px | 400 | 400 | 1.43 | normal |
| Badge / Tag | 12px | 500 | 510 | 1.33 | normal |
| Code | 14px (JetBrains) | 400 | 400 | 1.60 | normal |

## 4. Component Stylings

### Buttons

**Primary (Light)**
- Bg: `#0a72ef`, Text: `#ffffff`, Radius: 6px, Pad: 8px 16px, Hover: darker blue

**Primary (Dark)**
- Bg: `#5e6ad2`, Text: `#ffffff`, Radius: 6px, Pad: 8px 16px, Hover: `#7170ff`

**Secondary (Light)**
- Bg: `rgba(0,0,0,0.04)`, Text: `#171717`, Radius: 6px, Border: shadow-as-border

**Secondary (Dark)**
- Bg: `rgba(255,255,255,0.04)`, Text: `#d0d6e0`, Radius: 6px, Border: `1px solid rgba(255,255,255,0.08)`

**Ghost** — transparent bg, hover bg tint (same as above)

### Tags
- Light: `#ebf5ff` bg, `#0068d6` text, 9999px radius, 2px 10px pad
- Dark: `rgba(255,255,255,0.05)` bg, `#d0d6e0` text, 9999px radius, 2px 10px pad, `1px solid rgba(255,255,255,0.08)` border

### Cards
- Light: `#ffffff`, shadow-as-border + multi-layer shadow stack (see Section 6)
- Dark: `#191a1b` bg, `1px solid rgba(255,255,255,0.08)` border

### Inputs
- Light: `#ffffff`, shadow-as-border, focus blue ring
- Dark: `rgba(255,255,255,0.02)`, `1px solid rgba(255,255,255,0.08)`, focus indigo ring

## 5. Layout Principles

- Base unit: 8px
- Sidebar: 260px
- Header: 56px (light), 52px (dark)
- Max content: 1200px
- Note editor: max-width 800px centered
- Section spacing: 48-64px

## 6. Depth & Elevation

### Light (Vercel shadow-as-border)

| Level | Treatment | Use |
|-------|-----------|-----|
| Flat | No shadow | Page background |
| Ring | `rgba(0,0,0,0.08) 0px 0px 0px 1px` | Cards, inputs, borders |
| Card | Ring + `rgba(0,0,0,0.04) 0px 2px 2px` + inner `#fafafa` ring | Standard cards |
| Deep | Full multi-layer stack | Editor card, modals |

### Dark (Linear luminance stacking)

| Level | Bg Luminance | Border | Use |
|-------|-------------|--------|-----|
| Canvas | `#08090a` | none | Root |
| Panel | `#0f1011` | `rgba(255,255,255,0.05)` | Sidebar |
| Surface | `#191a1b` | `rgba(255,255,255,0.08)` | Cards |
| Elevated | `rgba(255,255,255,0.05)` bg | `rgba(255,255,255,0.08)` | Modals |

## 7. Do's and Don'ts

### Do
- Use shadow-as-border technique in light theme
- Use luminance-stacking for elevation in dark theme
- Keep colors achromatic — accent is for discovery/CTAs only
- Apply negative letter-spacing at display sizes
- Use Inter at 400/500/600 (light) or 400/510/590 (dark)

### Don't
- Don't mix warm and cool tones within a theme
- Don't use heavy borders — whisper-weight only
- Don't use pill radius on primary action buttons
- Don't skip the inner `#fafafa` ring on light cards

## 8. Responsive Behavior

Same breakpoints as Notion variant: Mobile <640px, Tablet 640-1024px, Desktop 1024-1440px, Large >1440px.

## 9. Agent Prompt Guide

### Light Theme Quick Refs
- Accent: `#0a72ef`, Page: `#ffffff`, Text: `#171717`, Secondary: `#4d4d4d`
- Border: `0px 0px 0px 1px rgba(0,0,0,0.08)`
- Tag: `#ebf5ff` / `#0068d6`
- Card shadow: `rgba(0,0,0,0.08) 0px 0px 0px 1px, rgba(0,0,0,0.04) 0px 2px 2px, #fafafa 0px 0px 0px 1px`

### Dark Theme Quick Refs
- Accent: `#5e6ad2`, Page: `#08090a`, Text: `#f7f8f8`, Secondary: `#d0d6e0`
- Border: `1px solid rgba(255,255,255,0.08)`, Subtle: `1px solid rgba(255,255,255,0.05)`
- Tag: `rgba(255,255,255,0.05)` / `#d0d6e0`, border `1px solid rgba(255,255,255,0.08)`
- Surface: `#191a1b`, Panel: `#0f1011`
