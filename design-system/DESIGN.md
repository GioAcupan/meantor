---
version: "1.0"
name: "Meantor Design System"
description: "A reusable glassmorphism design system built around the Forest Deep emerald palette, Verdant gradients, grain textures, and edge-lit glass cards. Dark-first with full light mode support."
brand_color: "#059669"
gradient_name: "Verdant"
font: "Plus Jakarta Sans"
shape_language: "Pill / Capsule (100px radius)"
---

# Meantor Design System

## Overview

A premium glassmorphism design system. Dark-first, with a deep, editorial **Forest Deep** emerald brand color, **Verdant** gradient accents (lime → emerald → forest), mesh-gradient backgrounds, grain texture, and edge-lit glass surfaces.

**Composition cues:**
- Layout: Flex / CSS Grid
- Content Width: Constrained (max 1200px) with full-bleed backgrounds
- Framing: Glass-first surfaces
- Shape Language: Pill / Capsule (100px radius)
- Motion: Moderate, interface-led

---

## Colors

### Brand — Forest Deep

The primary palette is a deep, sophisticated emerald green. Grounded, premium, editorial.

| Token              | Hex       | Usage                                    |
|--------------------|-----------|------------------------------------------|
| `--brand-50`       | `#E6F4ED` | Tinted backgrounds, hover fills (light)  |
| `--brand-100`      | `#C2E4D1` | Light accent backgrounds                 |
| `--brand-200`      | `#8FCDAE` | Subtle highlights, progress bars         |
| `--brand-300`      | `#5FB78C` | Secondary accents, icons                 |
| `--brand-400`      | `#2E9F6A` | Hover states on primary                  |
| `--brand-500`      | `#059669` | **Primary brand color** — buttons, links, focus rings |
| `--brand-600`      | `#047857` | Pressed/active states                    |
| `--brand-700`      | `#065F46` | Dark accent, borders in light mode       |
| `--brand-800`      | `#064E3B` | Deep accent, text on light backgrounds   |
| `--brand-900`      | `#022C22` | Darkest — sparingly for contrast         |

**Primary RGB triplet (for `rgba()` use):** `5, 150, 105`

### Semantic Colors

| Token               | Dark Mode                        | Light Mode                        |
|----------------------|----------------------------------|-----------------------------------|
| `--bg-base`          | `#07100B`                        | `#F0F5F1`                         |
| `--bg-surface`       | `rgba(18,28,22,0.85)`            | `rgba(255,255,255,0.7)`           |
| `--bg-elevated`      | `rgba(26,38,30,0.9)`             | `rgba(255,255,255,0.85)`          |
| `--text-primary`     | `#EAF2EC`                        | `#0F1A13`                         |
| `--text-secondary`   | `rgba(234,242,236,0.6)`          | `rgba(15,26,19,0.55)`             |
| `--text-muted`       | `rgba(234,242,236,0.35)`         | `rgba(15,26,19,0.35)`             |
| `--border-subtle`    | `rgba(255,255,255,0.06)`         | `rgba(0,0,0,0.06)`                |
| `--border-default`   | `rgba(255,255,255,0.1)`          | `rgba(0,0,0,0.1)`                 |
| `--border-strong`    | `rgba(255,255,255,0.18)`         | `rgba(0,0,0,0.18)`                |
| `--accent-glow`      | `rgba(5,150,105,0.15)`           | `rgba(5,150,105,0.12)`            |

### Signal Colors

| Token              | Value       | Usage                  |
|--------------------|-------------|------------------------|
| `--signal-success` | `#22C55E`   | Positive states        |
| `--signal-warning` | `#FBBF24`   | Caution states         |
| `--signal-error`   | `#EF4444`   | Destructive/error      |
| `--signal-info`    | `#3B82F6`   | Informational          |

> Note: `--signal-success` (`#22C55E`) is intentionally distinct from `--brand-500` (`#059669`) so success messages don't get confused with brand surfaces.

---

## Gradients

### Verdant (Primary Gradient)

Lime → Emerald → Forest. Used for accent elements, hero treatments, badges, and decorative bars.

```css
/* Standard */
background: linear-gradient(135deg, #84CC16, #10B981, #047857);

/* Horizontal */
background: linear-gradient(90deg, #84CC16, #10B981, #047857);

/* Vertical */
background: linear-gradient(180deg, #84CC16, #10B981, #047857);
```

**Usage:** Gradient text, accent bars, selected state borders, hero backgrounds, badge fills, premium CTA buttons.

**Don't:** use for large background fills — it's an accent. Don't extend beyond 3 stops.

### Mesh Background

Multi-hue ambient glow on the base color. Creates depth and dimension.

```css
/* Dark mode */
background:
  radial-gradient(ellipse at 20% 50%, rgba(4,60,32,0.65) 0%, transparent 50%),
  radial-gradient(ellipse at 80% 20%, rgba(10,30,50,0.40) 0%, transparent 50%),
  radial-gradient(ellipse at 50% 80%, rgba(35,50,15,0.35) 0%, transparent 50%),
  #07100B;

/* Light mode */
background:
  radial-gradient(ellipse at 20% 50%, rgba(132,204,22,0.12) 0%, transparent 50%),
  radial-gradient(ellipse at 80% 20%, rgba(16,185,129,0.08) 0%, transparent 50%),
  radial-gradient(ellipse at 50% 80%, rgba(45,145,110,0.08) 0%, transparent 50%),
  #F0F5F1;
```

---

## Grain Texture

A subtle film grain overlay on all pages for tactile depth. Applied as a fixed, full-viewport pseudo-element.

```css
.grain-overlay {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 9999;
  opacity: 0.035;
  background-image: url("data:image/svg+xml,..."); /* fractalNoise SVG */
  background-repeat: repeat;
  background-size: 200px;
  mix-blend-mode: overlay;
}
```

**Rules:**
- Always present on every page
- `z-index: 9999` so it sits above all content
- `pointer-events: none` so it never blocks interaction
- `opacity: 0.035` — subtle enough to not interfere with readability

---

## Typography

### Font: Plus Jakarta Sans

Single-family system. Versatile, geometric, modern. All weights from 300–800.

```css
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

--font-sans: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
```

### Type Scale

| Token           | Size    | Weight | Line Height | Letter Spacing | Usage                    |
|-----------------|---------|--------|-------------|----------------|--------------------------|
| `display-xl`    | 72px    | 800    | 1.0         | -0.04em        | Hero headlines           |
| `display-lg`    | 48px    | 800    | 1.1         | -0.03em        | Section titles           |
| `heading-lg`    | 32px    | 700    | 1.2         | -0.02em        | Card titles, h2          |
| `heading-md`    | 24px    | 700    | 1.3         | -0.02em        | Sub-headings, h3         |
| `heading-sm`    | 20px    | 700    | 1.4         | -0.01em        | Small headings, h4       |
| `body-lg`       | 18px    | 400    | 1.7         | 0              | Lead paragraphs          |
| `body-md`       | 16px    | 400    | 1.6         | 0              | Default body text        |
| `body-sm`       | 14px    | 400    | 1.5         | 0              | Secondary text, captions |
| `caption`       | 12px    | 600    | 1.4         | 0.06em         | Labels, metadata (uppercase) |
| `overline`      | 11px    | 700    | 1.3         | 0.08em         | Section badges (uppercase) |

### Gradient Text (Display)

For hero and display-level headings, apply the Verdant gradient:

```css
.gradient-text {
  background: linear-gradient(135deg, #84CC16, #10B981, #047857);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
```

---

## Surfaces — Glass System

Three glass recipes. Use one per surface — never stack them.

### polaris-glass-default

Standard frosted glass. Good for primary content cards, dashboards, sidebars.

```css
.polaris-glass-default {
  background: rgba(255, 255, 255, 0.06);  /* dark */
  /*          rgba(255, 255, 255, 0.7);       light */
  backdrop-filter: blur(24px);
  border: 1px solid rgba(255, 255, 255, 0.12);
  box-shadow:
    0 10px 25px -5px rgba(5,150,105,0.06),
    0 8px 10px -6px rgba(0,0,0,0.1);
  border-radius: 24px;
}
```

### polaris-glass-liquid

iOS-style thin refractive glass with diagonal specular streak. For floating elements, modals, tooltips.

```css
.polaris-glass-liquid {
  position: relative;
  background: rgba(255, 255, 255, 0.04);  /* dark */
  backdrop-filter: blur(40px) saturate(1.8);
  border: 0.5px solid rgba(255, 255, 255, 0.2);
  box-shadow:
    0 8px 32px -8px rgba(0,0,0,0.3),
    inset 0 1px 0 rgba(255,255,255,0.1);
  border-radius: 24px;
  overflow: hidden;
  isolation: isolate;
}

/* Diagonal specular streak */
.polaris-glass-liquid::before {
  content: "";
  position: absolute;
  inset: 0;
  border-radius: inherit;
  pointer-events: none;
  background: linear-gradient(
    135deg,
    rgba(255,255,255,0.3) 0%,
    rgba(255,255,255,0) 35%,
    rgba(255,255,255,0) 65%,
    rgba(255,255,255,0.15) 100%
  );
  mix-blend-mode: screen;
  z-index: 0;
}

.polaris-glass-liquid > * {
  position: relative;
  z-index: 1;
}
```

### polaris-glass-fluent

Windows 11-style milky acrylic. For navigation, toolbars, panels.

```css
.polaris-glass-fluent {
  background: rgba(255, 255, 255, 0.10);  /* dark */
  backdrop-filter: blur(30px) saturate(1.5);
  border: 1px solid rgba(255, 255, 255, 0.15);
  box-shadow:
    inset 0 1px 0 rgba(255,255,255,0.12),
    0 4px 16px -4px rgba(0,0,0,0.2);
  border-radius: 24px;
}
```

---

## Edge Lighting

Two edge lighting treatments for cards:

### Top Highlight (Default — Desktop)

A single bright specular line across the top edge. Appears on hover.

```css
.edge-top-highlight::after {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 1px;
  background: linear-gradient(90deg,
    transparent,
    rgba(255,255,255,0.5) 30%,
    rgba(255,255,255,0.8) 50%,
    rgba(255,255,255,0.5) 70%,
    transparent
  );
  opacity: 0;
  transition: opacity 250ms;
}

.edge-top-highlight:hover::after { opacity: 1; }
```

### Full Border Glow (Mobile / Always-On)

Soft emerald glow around the entire border. Used when hover is unavailable (touch devices) or for emphasis.

```css
.edge-full-glow {
  border-color: rgba(5, 150, 105, 0.3);
  box-shadow:
    0 0 20px -4px rgba(5,150,105,0.2),
    inset 0 0 20px -10px rgba(5,150,105,0.1);
}
```

**Responsive strategy:**
- Desktop: Top Highlight on hover
- Mobile (`max-width: 768px`): Full Border Glow always-on for key cards

---

## Components

### Shape Language: Pill / Capsule

All interactive components use `border-radius: 100px` (full pill). This creates a bold, distinctive, modern aesthetic.

### Buttons

```css
/* Primary — filled */
.btn-primary {
  padding: 12px 28px;
  border-radius: 100px;
  border: none;
  background: var(--brand-500);  /* #059669 */
  color: white;
  font-family: var(--font-sans);
  font-weight: 600;
  font-size: 0.875rem;
  box-shadow: 0 2px 10px -2px rgba(5,150,105,0.4);
  transition: all 150ms cubic-bezier(0.4, 0, 0.2, 1);
}
.btn-primary:hover {
  filter: brightness(1.08);
  transform: translateY(-1px);
  box-shadow: 0 4px 20px -4px rgba(5,150,105,0.55);
}

/* Secondary — outlined */
.btn-secondary {
  padding: 12px 28px;
  border-radius: 100px;
  border: 1.5px solid var(--brand-500);
  background: transparent;
  color: var(--brand-500);
  font-weight: 600;
}
.btn-secondary:hover { background: var(--accent-glow); }

/* Ghost — minimal */
.btn-ghost {
  padding: 12px 28px;
  border-radius: 100px;
  border: 1px solid var(--border-default);
  background: transparent;
  color: var(--text-secondary);
  font-weight: 500;
}
.btn-ghost:hover {
  color: var(--text-primary);
  background: var(--accent-glow);
}

/* Gradient — premium CTA */
.btn-gradient {
  padding: 12px 28px;
  border-radius: 100px;
  border: none;
  background: linear-gradient(135deg, #84CC16, #10B981, #047857);
  color: white;
  font-weight: 700;
  box-shadow: 0 4px 20px -4px rgba(5,150,105,0.4);
}
```

### Badges

```css
.badge {
  padding: 4px 14px;
  border-radius: 100px;
  font-size: 0.75rem;
  font-weight: 600;
}
.badge-filled    { background: var(--brand-500); color: white; }
.badge-outline   { border: 1px solid var(--brand-500); color: var(--brand-500); background: transparent; }
.badge-subtle    { background: var(--accent-glow); color: var(--brand-500); }
.badge-gradient  { background: linear-gradient(135deg,#84CC16,#10B981,#047857); color: white; }
.badge-success   { background: rgba(34,197,94,0.15); color: #22C55E; border: 1px solid rgba(34,197,94,0.3); }
.badge-error     { background: rgba(239,68,68,0.15); color: #EF4444; border: 1px solid rgba(239,68,68,0.3); }
```

### Inputs

```css
.input {
  width: 100%;
  padding: 12px 24px;
  border-radius: 100px;
  border: 1px solid var(--border-default);
  background: var(--input-bg);
  color: var(--text-primary);
  font-family: var(--font-sans);
  font-size: 0.875rem;
  transition: all 150ms;
}
.input:focus {
  border-color: var(--brand-500);
  box-shadow: 0 0 0 3px var(--accent-glow);
  outline: none;
}
```

---

## Spacing

| Token          | Value  | Usage                          |
|----------------|--------|--------------------------------|
| `--space-1`    | 4px    | Tight gaps, icon padding       |
| `--space-2`    | 8px    | Inline spacing, badge padding  |
| `--space-3`    | 12px   | Component internal padding     |
| `--space-4`    | 16px   | Default gap                    |
| `--space-5`    | 20px   | Card internal padding          |
| `--space-6`    | 24px   | Section sub-gaps               |
| `--space-8`    | 32px   | Card padding, section headers  |
| `--space-10`   | 40px   | Page margins                   |
| `--space-12`   | 48px   | Section vertical spacing       |
| `--space-16`   | 64px   | Major section breaks           |
| `--space-20`   | 80px   | Hero/footer spacing            |

---

## Border Radius

| Token            | Value    | Usage                        |
|------------------|----------|------------------------------|
| `--radius-sm`    | 8px      | Small inner elements         |
| `--radius-md`    | 12px     | Inputs (textarea), tooltips  |
| `--radius-lg`    | 16px     | Inner cards, nested surfaces |
| `--radius-xl`    | 24px     | Primary cards, glass panels  |
| `--radius-pill`  | 100px    | Buttons, badges, chips       |

---

## Motion

| Token                  | Value                                  | Usage                        |
|------------------------|----------------------------------------|------------------------------|
| `--transition-fast`    | `150ms cubic-bezier(0.4, 0, 0.2, 1)`  | Hover, focus, micro states   |
| `--transition-default` | `250ms cubic-bezier(0.4, 0, 0.2, 1)`  | Panel transitions, toggles   |
| `--transition-smooth`  | `400ms cubic-bezier(0.16, 1, 0.3, 1)` | Card lifts, page enters      |

**Hover patterns:**
- Buttons: `translateY(-1px)` + enhanced shadow
- Cards: `translateY(-4px)` + border brighten + edge light appear
- Links/text: color transition only

---

## Do's and Don'ts

### Do
- Use the Forest Deep palette as the sole brand accent
- Apply grain overlay on every page
- Use pill radius for all interactive elements (buttons, badges, inputs, chips)
- Keep glass surfaces consistent — pick exactly one of the three recipes per surface
- Use the Verdant gradient for premium / CTA moments
- Apply Top Highlight on desktop, Full Border Glow on mobile
- Reserve `--signal-*` colors for actual state semantics (success, error, etc.)

### Don't
- Don't introduce additional accent hues outside signal colors
- Don't mix border-radius styles (no mixing pill + sharp on the same level)
- Don't use flat/opaque cards — always use a glass recipe
- Don't exceed moderate motion — no spring physics or > 500ms animations
- Don't apply grain at opacity > 0.05 — it should be felt, not seen
- Don't use the Verdant gradient for large background fills — it's an accent
- Don't use `--brand-500` for success states (use `--signal-success`)

---

## File Structure

```
design-system/
├── DESIGN.md          # This file — canonical spec
├── reference.html     # Visual reference page
└── reference.css      # Stylesheet for reference page

.cursor/
└── rules/
    └── frontend.mdc   # Cursor rule binding AI agents to this system
```

When using this system in an app, ship the tokens as CSS custom properties on `:root` and `[data-theme]`, exactly as shown in `reference.css`.
