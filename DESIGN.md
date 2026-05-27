# Design System: ureka

> Based on Notion's warm minimalism, adapted for a personal knowledge discovery platform.

## 1. Visual Theme & Atmosphere

ureka's interface inherits Notion's philosophy: a blank canvas that gets out of your way, allowing knowledge to breathe. The design is built on warm neutrals — not cold grays — creating an approachable minimalism that feels like quality paper rather than sterile glass. Every surface carries a yellow-brown undertone, giving the interface a tactile, almost analog warmth that invites reading and reflection.

What distinguishes ureka from Notion is the **discovery accent**: a golden-amber (`#e5a024`) that replaces Notion's blue as the signature brand color, evoking the "Eureka!" moment — the spark of insight, the warmth of discovery. This amber is used sparingly for primary CTAs, the discovery feed highlights, and the "serendipity" moments.

The page canvas is warm white (`#f6f5f4`) for reading surfaces, with pure white (`#ffffff`) reserved for note editor cards. Text is warm near-black (`rgba(0,0,0,0.95)`) — never pure black. Borders are ultra-thin whispers (`1px solid rgba(0,0,0,0.1)`), creating structure without visual weight.

**Key Characteristics:**
- Warm neutral palette inherited from Notion: grays carry yellow-brown undertones
- Golden-amber (`#e5a024`) as the "discovery" brand accent — the spark of insight
- Near-black text via `rgba(0,0,0,0.95)` for softened reading comfort
- Whisper-weight borders: `1px solid rgba(0,0,0,0.1)` throughout
- Multi-layer shadow stacks with sub-0.05 opacity
- Pill badges for tags (9999px radius) with tinted amber backgrounds
- 8px base spacing unit with organic, non-rigid scale
- Clean note editor surfaces elevated above warm reading backgrounds

## 2. Color Palette & Roles

### Primary
- **ureka Near Black** (`rgba(0,0,0,0.95)`): Primary text, headings, note content. The 95% opacity softens pure black.
- **Pure White** (`#ffffff`): Note editor card surface, button text on amber.
- **Discovery Amber** (`#e5a024`): Primary CTA, "Eureka" moments, discovery feed highlights, link color — the only saturated color in core UI.
- **Amber Active** (`#c4881b`): Button active/pressed state — darker variant.

### Warm Neutral Scale (inherited from Notion)
- **Warm White** (`#f6f5f4`): Page background, sidebar surface, section alternation.
- **Warm Dark** (`#31302e`): Dark sidebar variant, dark section text.
- **Warm Gray 500** (`#615d59`): Secondary text, descriptions, note excerpts.
- **Warm Gray 300** (`#a39e98`): Placeholder text, disabled states, timestamps.

### Semantic Accent Colors
- **Teal** (`#2a9d99`): Tag color — knowledge, connection.
- **Green** (`#1aae39`): Success states, sync indicator.
- **Pink** (`#ff64c8`): AI-generated content badge, discovery highlights.
- **Purple** (`#391c57`): Graph view nodes, deep knowledge connections.
- **Orange** (`#dd5b00`): Import status warning, attention indicators.
- **Slate Blue** (`#4a6fa5`): Daily note date indicator, category markers.

### Interactive
- **Link Amber** (`#e5a024`): Primary link color with underline-on-hover.
- **Focus Amber** (`#d4941a`): Focus ring on interactive elements.
- **Badge Amber Bg** (`#fef8ee`): Tag pill badge background, tinted amber surface.
- **Badge Amber Text** (`#c4881b`): Tag pill badge text.
- **AI Badge Bg** (`#f8f0ff`): AI content badge background (tinted purple).
- **AI Badge Text** (`#7c3aed`): AI content badge text.

### Shadows & Depth
- **Card Shadow**: `rgba(0,0,0,0.04) 0px 4px 18px, rgba(0,0,0,0.027) 0px 2.025px 7.847px, rgba(0,0,0,0.02) 0px 0.8px 2.925px, rgba(0,0,0,0.01) 0px 0.175px 1.04px`
- **Deep Shadow** (modals, graph view): `rgba(0,0,0,0.01) 0px 1px 3px, rgba(0,0,0,0.02) 0px 3px 7px, rgba(0,0,0,0.02) 0px 7px 15px, rgba(0,0,0,0.04) 0px 14px 28px, rgba(0,0,0,0.05) 0px 23px 52px`
- **Whisper Border**: `1px solid rgba(0,0,0,0.1)`

## 3. Typography Rules

### Font Family
- **Primary**: `Inter`, with fallbacks: `-apple-system, system-ui, Segoe UI, Helvetica, Apple Color Emoji, Arial, Segoe UI Emoji, Segoe UI Symbol`
- **Code**: `JetBrains Mono, Fira Code, monospace` for code blocks in notes.

### Hierarchy

| Role | Font | Size | Weight | Line Height | Letter Spacing | Notes |
|------|------|------|--------|-------------|----------------|-------|
| Page Heading | Inter | 40px (2.50rem) | 700 | 1.20 | -0.75px | Discovery Wall title, Graph title |
| Section Title | Inter | 26px (1.63rem) | 700 | 1.23 | -0.625px | Sidebar sections, content headers |
| Card Title | Inter | 22px (1.38rem) | 700 | 1.27 | -0.25px | Note cards, discovery cards |
| Note Title | Inter | 28px (1.75rem) | 700 | 1.30 | -0.5px | Note editor title input |
| Body Large | Inter | 18px (1.13rem) | 400 | 1.60 | normal | Note excerpts, discovery descriptions |
| Body | Inter | 16px (1.00rem) | 400 | 1.50 | normal | Standard reading text, note content |
| Body Medium | Inter | 16px (1.00rem) | 500 | 1.50 | normal | Navigation labels, sidebar items |
| Body Semibold | Inter | 16px (1.00rem) | 600 | 1.50 | normal | Active nav item, strong labels |
| Nav / Button | Inter | 15px (0.94rem) | 600 | 1.33 | normal | Navigation links, button text |
| Caption | Inter | 14px (0.88rem) | 500 | 1.43 | normal | Note metadata, date labels |
| Caption Light | Inter | 14px (0.88rem) | 400 | 1.43 | normal | Secondary metadata |
| Badge / Tag | Inter | 12px (0.75rem) | 600 | 1.33 | 0.125px | Tag pills, status badges, AI labels |
| Code | JetBrains Mono | 14px (0.88rem) | 400 | 1.60 | normal | Inline code, code blocks |
| Micro | Inter | 12px (0.75rem) | 400 | 1.33 | 0.125px | Timestamps, word count |

### Principles
- **Compression at scale**: Display headings use negative letter-spacing, progressively relaxing to normal at body sizes.
- **Four-weight system**: 400 (body/reading), 500 (UI/interactive), 600 (emphasis/navigation), 700 (headings).
- **Warm scaling**: Line height tightens as size increases — 1.50 at body, 1.23 at section headings.
- **Badge micro-tracking**: 12px badge text uses positive letter-spacing (0.125px) for legibility.

## 4. Component Stylings

### Buttons

**Primary Amber**
- Background: `#e5a024` (Discovery Amber)
- Text: `#ffffff`
- Padding: 8px 20px
- Radius: 6px
- Border: `1px solid transparent`
- Hover: background darkens to `#d4941a`
- Active: scale(0.97) transform
- Focus: `2px solid #d4941a` outline
- Use: Primary CTA ("New Note", "Save", "Search")

**Secondary**
- Background: `rgba(0,0,0,0.05)`
- Text: `rgba(0,0,0,0.95)`
- Padding: 8px 16px
- Radius: 6px
- Hover: background darkens to `rgba(0,0,0,0.08)`
- Use: Cancel, secondary actions, filters

**Ghost / Icon Button**
- Background: transparent
- Text: `rgba(0,0,0,0.95)`
- Padding: 6px 8px
- Radius: 6px
- Hover: background `rgba(0,0,0,0.05)`
- Use: Toolbar actions, sidebar toggles, close buttons

**Danger Button**
- Background: transparent
- Text: `#dc2626`
- Border: `1px solid rgba(220,38,38,0.2)`
- Hover: background `#fef2f2`
- Use: Delete note, remove tag, archive

### Tag / Pill Badge
- Background: `#fef8ee` (tinted amber)
- Text: `#c4881b`
- Padding: 2px 8px
- Radius: 9999px (full pill)
- Font: 12px Inter weight 600, letter-spacing 0.125px
- Hover: background darkens to `#fef3d9`, shows remove button
- Use: Note tags, category labels, status badges
- AI variant: Background `#f8f0ff`, Text `#7c3aed`

### Cards & Containers

**Note Card (list view)**
- Background: `#ffffff`
- Border: `1px solid rgba(0,0,0,0.08)`
- Radius: 10px
- Padding: 16px 20px
- Shadow: `rgba(0,0,0,0.02) 0px 2px 8px`
- Hover: shadow intensifies to card shadow, border darkens slightly
- Title: 22px Inter weight 700, letter-spacing -0.25px
- Excerpt: 16px Inter weight 400, color `#615d59`, 2-line clamp
- Meta: 14px Inter weight 400, color `#a39e98`

**Discovery Card**
- Background: `#ffffff`
- Border: `1px solid rgba(0,0,0,0.08)`
- Radius: 12px
- Padding: 20px 24px
- Shadow: full card shadow (4-layer)
- Accent left border: 3px amber on hover
- "Rediscover" badge: amber pill at top-right

**Note Editor Card**
- Background: `#ffffff`
- Border: `1px solid rgba(0,0,0,0.1)`
- Radius: 8px
- Shadow: full card shadow
- Full-width, max-width 800px centered
- Title input at top, editor body below

### Sidebar
- Background: `#f6f5f4` (warm white)
- Border right: `1px solid rgba(0,0,0,0.08)`
- Width: 260px (collapsible to 0)
- Nav items: 16px Inter weight 500, color `rgba(0,0,0,0.95)`
- Active nav item: background `rgba(229,160,36,0.08)`, left border 3px amber
- Hover: background `rgba(0,0,0,0.04)`
- Search bar at top with whisper border

### Inputs & Forms
- Background: `#ffffff`
- Text: `rgba(0,0,0,0.95)`
- Border: `1px solid rgba(0,0,0,0.15)`
- Padding: 8px 12px
- Radius: 6px
- Focus: border `#e5a024`, ring `0px 0px 0px 3px rgba(229,160,36,0.15)`
- Placeholder: `#a39e98`
- Search variant: icon prefix (magnifier), slightly larger padding

### Navigation (Header)
- Background: `#ffffff`
- Border bottom: `1px solid rgba(0,0,0,0.08)`
- Height: 56px
- Left: sidebar toggle + logo
- Center: global search (Cmd+K)
- Right: new note button (amber), user avatar

### Code Block
- Background: `#f6f5f4` (warm white)
- Text: `rgba(0,0,0,0.95)`
- Font: JetBrains Mono 14px
- Padding: 16px
- Radius: 8px
- Border: `1px solid rgba(0,0,0,0.08)`
- Language label: top-right pill badge

### Graph / Knowledge Map
- Background: `#ffffff`
- Node default: warm gray circle (`#615d59`)
- Node active: amber circle (`#e5a024`)
- Node hover: larger radius + shadow
- Edge: thin `1px solid rgba(0,0,0,0.08)`
- Canvas: zoom + pan with controls overlay

### AI Chat Panel
- Background: `#ffffff`
- User message: right-aligned, `#f6f5f4` bubble, 8px radius
- AI message: left-aligned, white bubble with whisper border
- Stream indicator: amber pulsing dot
- Source citation: pill badges linking to source notes
- Input: bottom-fixed, whisper border top

### Discovery Wall
- Background: warm white section (`#f6f5f4`)
- Section title: 40px Inter weight 700, letter-spacing -0.75px
- Card grid: 2-3 columns, masonry-like layout for inspiration cards
- "Serendipity" card: distinct amber accent border, random note reveal animation

## 5. Layout Principles

### Spacing System
- Base unit: 8px
- Scale: 2, 4, 6, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80px
- Card padding: 16-24px
- Section spacing: 48-64px vertical
- Sidebar width: 260px

### Grid & Container
- Max content width: 1200px
- Note editor: max-width 800px, centered
- Note list: responsive grid (1-3 columns)
- Discovery: 2-3 column masonry
- Graph: full-width canvas, controls overlay

### Whitespace Philosophy
- **Generous vertical rhythm**: 48-64px between major sections
- **Warm alternation**: Sidebar (`#f6f5f4`) beside white content area (`#ffffff`)
- **Content-first density**: Body text compact (line-height 1.50) but surrounded by ample margin

### Border Radius Scale
- Micro (4px): Inline code, small badges
- Standard (6px): Buttons, inputs, search bar
- Comfortable (8px): Cards, panels, code blocks
- Large (10-12px): Discovery cards, featured content
- Pill (9999px): Tags, badges, status pills

### Dark Mode (Phase 2+)
- Page background: warm dark (`#191918`)
- Card surface: `#252524`
- Text: `rgba(255,255,255,0.92)`
- Amber accent: `#f0b83b` (lighter for dark)
- Warm grays inverted with brownish undertones
- Shadows: `rgba(0,0,0,0.3)` stacking

## 6. Depth & Elevation

| Level | Treatment | Use |
|-------|-----------|-----|
| Flat (Level 0) | No shadow, no border | Page background, sidebar surface |
| Whisper (Level 1) | `1px solid rgba(0,0,0,0.1)` | Card borders, section dividers |
| Soft Card (Level 2) | 4-layer shadow (max opacity 0.04) | Note cards, discovery cards |
| Deep Card (Level 3) | 5-layer shadow (max opacity 0.05, 52px blur) | Editor card, modals, graph panel |
| Focus | 3px amber ring | Keyboard focus |

**Shadow Philosophy**: Shadows use multiple layers with extremely low individual opacity (0.01-0.05) that accumulate into soft, natural-looking elevation. The amber accent color never appears in shadows — depth is neutral territory.

## 7. Do's and Don'ts

### Do
- Use warm white (`#f6f5f4`) for backgrounds and sidebars — the warm neutral IS the ureka personality
- Use amber (`#e5a024`) only for discovery moments, primary CTAs, and the "Eureka" spark
- Keep borders whisper-thin: `1px solid rgba(0,0,0,0.1)`
- Use multi-layer shadows with sub-0.05 opacity for natural elevation
- Use pill badges (9999px) for all tags and status indicators
- Maintain generous vertical rhythm with 48-64px section spacing
- Use Inter at four weights: 400 (read), 500 (interact), 600 (emphasize), 700 (announce)
- Show the discovery amber accent when surfacing related or rediscovered notes
- Keep the note editor as the cleanest, most elevated surface — it's the user's canvas

### Don't
- Don't use cool blue-grays — all grays have warm yellow-brown undertones
- Don't use borders heavier than `rgba(0,0,0,0.15)` — never chunky
- Don't overuse amber — it should signal discovery, not decorate
- Don't apply generic drop shadows — use the 4-layer or 5-layer shadow stacks
- Don't use sharp corners (<4px) on interactive elements
- Don't reduce body line-height below 1.40
- Don't mix conflicting accent colors in the same view
- Don't skip the focus ring on interactive elements

## 8. Responsive Behavior

### Breakpoints
| Name | Width | Key Changes |
|------|-------|-------------|
| Mobile | <640px | Single column, hidden sidebar (hamburger), full-width editor |
| Tablet | 640-1024px | Collapsible sidebar, 1-2 column note grid |
| Desktop | 1024-1440px | Full sidebar, 2-3 column grid, centered editor (800px) |
| Large | >1440px | Centered layout, generous margins |

### Collapsing Strategy
- Sidebar: persistent at desktop, overlay drawer at tablet, full dismiss at mobile
- Note cards: 3-column → 2-column → single column stacked
- Discovery: masonry 3-col → 2-col → single column
- Editor: full-width on mobile, 800px centered on desktop
- Header: full search bar → icon-only → collapsed into sidebar

### Touch Targets
- Buttons: minimum 36px height
- Nav items: 40px height in sidebar
- Tag pills: 24px height with 8px horizontal padding
- Close/back buttons: 44px square

## 9. Agent Prompt Guide

### Quick Color Reference
- Brand/Discovery: Amber (`#e5a024`)
- Active Amber: (`#d4941a`)
- Page Background: Warm White (`#f6f5f4`)
- Card Surface: Pure White (`#ffffff`)
- Primary Text: Near Black (`rgba(0,0,0,0.95)`)
- Secondary Text: Warm Gray 500 (`#615d59`)
- Muted Text: Warm Gray 300 (`#a39e98`)
- Border: `1px solid rgba(0,0,0,0.1)`
- Tag Bg: (`#fef8ee`) / Tag Text: (`#c4881b`)
- AI Badge Bg: (`#f8f0ff`) / AI Badge Text: (`#7c3aed`)
- Focus Ring: (`rgba(229,160,36,0.15)`)

### Example Component Prompts
- "Create a note card: white background (`#ffffff`), 1px solid `rgba(0,0,0,0.08)` border, 10px radius. Use 4-layer card shadow. Title at 22px Inter weight 700, letter-spacing -0.25px. Excerpt at 16px weight 400, color `#615d59`, 2-line clamp. Tags as amber pill badges."
- "Build the sidebar: warm white background (`#f6f5f4`), right border `1px solid rgba(0,0,0,0.08)`, 260px width. Nav items at 16px Inter weight 500. Active item gets amber left border (3px) and `rgba(229,160,36,0.08)` background."
- "Design a tag pill: `#fef8ee` background, `#c4881b` text, 9999px radius, 2px 8px padding, 12px Inter weight 600, letter-spacing 0.125px."
- "Create the discovery feed heading: 40px Inter weight 700, letter-spacing -0.75px, color `rgba(0,0,0,0.95)`, with a decorative amber dot accent."
- "Style the primary button: `#e5a024` background, white text, 8px 20px padding, 6px radius, hover darkens to `#d4941a`, active scales to 0.97."

### Iteration Guide
1. Always use warm neutrals — Notion's warm white (`#f6f5f4`) is the atmospheric foundation
2. Letter-spacing scales inversely with font size
3. Four weights: 400 (read), 500 (interact), 600 (emphasize), 700 (announce)
4. Borders are whispers: `1px solid rgba(0,0,0,0.1)` — never heavier than `0.15`
5. Shadows use 4-5 layers with individual opacity never exceeding 0.05
6. Amber is for discovery — use it to highlight "Eureka" moments, not as decoration
7. Pill badges (9999px) for tags, 6px-10px radius for cards and buttons
8. The note editor is the user's sacred canvas — keep it clean, elevated, distraction-free
