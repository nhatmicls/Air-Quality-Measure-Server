# Design System - Tokens & Foundations

**Last Updated:** February 16, 2026

---

## Color System

### Primary Palette: EPA AQI Color Scale

```css
/* AQI Status Colors */
--aqi-good: #00E400;           /* 0-50: Good */
--aqi-moderate: #FFFF00;       /* 51-100: Moderate */
--aqi-usg: #FF7E00;            /* 101-150: Unhealthy for Sensitive Groups */
--aqi-unhealthy: #FF0000;      /* 151-200: Unhealthy */
--aqi-very-unhealthy: #8F3F97; /* 201-300: Very Unhealthy */
--aqi-hazardous: #7E0023;      /* 301+: Hazardous */
```

**Usage Guidelines:**
- Use for gauge backgrounds, card borders, alert banners, status indicators
- Always pair with numeric values (accessibility for colorblind users)
- Gradient overlays prohibited - solid color blocks only for clarity

### Neutral Palette: Industrial Grays

```css
/* Backgrounds */
--bg-primary: #0A0E14;         /* Main dashboard background */
--bg-secondary: #1A1F2E;       /* Card/panel background */
--bg-tertiary: #242B3D;        /* Elevated surfaces, modals */
--bg-hover: #2E3548;           /* Interactive hover states */

/* Borders & Dividers */
--border-primary: #3D4556;     /* Card borders, dividers */
--border-secondary: #4E5566;   /* Input borders */
--border-accent: #5E6576;      /* Active/focus borders */

/* Text */
--text-primary: #E8EAED;       /* Primary text, headings */
--text-secondary: #A8AAAD;     /* Secondary text, labels */
--text-tertiary: #6C6E71;      /* Disabled text, placeholders */
--text-inverse: #0A0E14;       /* Text on light backgrounds */
```

### Accent Colors

```css
/* Functional Accents */
--accent-info: #2196F3;        /* Information, links */
--accent-success: #00E400;     /* Success states (same as AQI Good) */
--accent-warning: #FF7E00;     /* Warnings (same as AQI USG) */
--accent-error: #FF0000;       /* Errors (same as AQI Unhealthy) */
--accent-primary: #00BCD4;     /* Primary actions, CTA buttons */
```

### Color Psychology & Rationale

- **Dark Theme**: Reduces eye strain for monitoring dashboards used in control rooms
- **EPA Alignment**: Instant recognition for users familiar with outdoor AQI standards
- **High Contrast**: Ensures readability at various display brightness levels
- **Color Accessibility**: 4.5:1 contrast ratio for normal text, 3:1 for large text (18px+)

---

## Typography System

### Font Selection: Roboto Mono + Space Grotesk

**Primary Font: Space Grotesk** (Headers, UI Labels)
- **Why**: Geometric sans-serif with technical feel, excellent Vietnamese diacritics support (ă, â, đ, ê, ô, ơ, ư)
- **Weights**: 400 (Regular), 500 (Medium), 700 (Bold)
- **Characteristics**: Sharp angles, rectangular letterforms, high x-height for readability
- **Usage**: Headings, navigation, buttons, card titles

**Secondary Font: Roboto Mono** (Data Values, Metrics)
- **Why**: Monospaced font ensures numerical alignment, professional monitoring interface aesthetic
- **Weights**: 400 (Regular), 500 (Medium), 700 (Bold)
- **Characteristics**: Consistent character width, optimized for tabular data
- **Usage**: AQI values, sensor readings, timestamps, data tables

**Fallback Stack**:
```css
--font-primary: 'Space Grotesk', 'Arial', sans-serif;
--font-mono: 'Roboto Mono', 'Courier New', monospace;
```

### Type Scale (4px Grid)

```css
/* Headings */
--text-h1: 32px;    /* Line-height: 40px, Weight: 700, Letter-spacing: -0.5px */
--text-h2: 24px;    /* Line-height: 32px, Weight: 700, Letter-spacing: -0.25px */
--text-h3: 20px;    /* Line-height: 28px, Weight: 500, Letter-spacing: 0 */
--text-h4: 16px;    /* Line-height: 24px, Weight: 500, Letter-spacing: 0 */

/* Body Text */
--text-body-lg: 16px;  /* Line-height: 24px, Weight: 400 */
--text-body-md: 14px;  /* Line-height: 20px, Weight: 400 */
--text-body-sm: 12px;  /* Line-height: 16px, Weight: 400 */

/* Data Display (Roboto Mono) */
--text-data-hero: 64px; /* Line-height: 72px, Weight: 700 - Main AQI value */
--text-data-lg: 32px;   /* Line-height: 40px, Weight: 500 - Parameter cards */
--text-data-md: 20px;   /* Line-height: 28px, Weight: 400 - Secondary metrics */
--text-data-sm: 14px;   /* Line-height: 20px, Weight: 400 - Timestamps */

/* Labels & UI */
--text-label: 12px;     /* Line-height: 16px, Weight: 500, Uppercase, Letter-spacing: 0.5px */
--text-caption: 11px;   /* Line-height: 16px, Weight: 400 */
```

### Typography Hierarchy Rules

1. **Headers (Space Grotesk)**: Use for section titles, navigation, card headers
2. **Data Values (Roboto Mono)**: All numeric values, timestamps, device IDs
3. **Body Text (Space Grotesk)**: Descriptions, help text, tooltips
4. **Line Height**: 1.5-1.6 for body text, 1.25 for headings, 1.125 for data values
5. **Vietnamese Support**: Both fonts render diacritics correctly - test with sample text "Chất lượng không khí"

---

## Spacing System (4px Base Grid)

```css
/* Base Unit: 4px */
--space-xs: 4px;     /* Tight spacing, icon gaps */
--space-sm: 8px;     /* Input padding, small margins */
--space-md: 12px;    /* Card padding, button padding */
--space-lg: 16px;    /* Section margins, card gaps */
--space-xl: 24px;    /* Large section spacing */
--space-2xl: 32px;   /* Component spacing */
--space-3xl: 48px;   /* Major section dividers */
--space-4xl: 64px;   /* Page-level spacing */
```

### Application Rules

- **Card Padding**: 16px (mobile), 24px (desktop)
- **Grid Gap**: 16px (mobile), 24px (tablet), 32px (desktop)
- **Component Margins**: 16px bottom margin for stacked components
- **Touch Targets**: Minimum 44x44px for mobile interactive elements

---

## Layout Grid System

### Desktop (1920px)

```
12-column grid
Column width: 136px
Gutter: 32px
Margin: 64px (left/right)
Max content width: 1792px
```

**Usage:**
- Main content: 8 columns (1120px)
- Sidebar navigation: 2 columns (304px)
- Dashboard cards: 4 columns each (576px) - 3 per row

### Tablet (768px)

```
8-column grid
Column width: 72px
Gutter: 24px
Margin: 32px (left/right)
Max content width: 704px
```

**Usage:**
- Main content: Full width
- Sidebar: Collapsible drawer
- Dashboard cards: 4 columns each (368px) - 2 per row

### Mobile (375px)

```
4-column grid
Column width: 73px
Gutter: 16px
Margin: 16px (left/right)
Max content width: 343px
```

**Usage:**
- Single column stacked layout
- Full-width cards
- Bottom sheet for details

---

## Responsive Breakpoints

```css
/* Mobile First Approach */
--breakpoint-sm: 375px;  /* Small mobile */
--breakpoint-md: 768px;  /* Tablet */
--breakpoint-lg: 1024px; /* Desktop */
--breakpoint-xl: 1440px; /* Large desktop */
--breakpoint-2xl: 1920px; /* Wide desktop */
```

**Behavior:**
- **375-767px**: Single column, stacked cards, hamburger menu, bottom sheets
- **768-1023px**: Two-column grid, collapsible sidebar, optimized charts
- **1024px+**: Multi-column dashboard, persistent sidebar, full data tables

---

## Accessibility Standards (WCAG 2.1 AA)

### Color Contrast

**Text Contrast Ratios:**
- Primary text on dark bg: 12.5:1 (#E8EAED on #0A0E14) ✓
- Secondary text on dark bg: 7.2:1 (#A8AAAD on #0A0E14) ✓
- AQI colors paired with text labels (not color-only)

**Interactive Elements:**
- Focus indicators: 2px solid accent-primary outline
- Keyboard navigation: Tab order follows visual layout
- Touch targets: Minimum 44x44px

### Screen Reader Support

- Semantic HTML5 (header, nav, main, article, aside)
- ARIA labels for icon buttons
- ARIA live regions for real-time data updates
- Alt text for all images/icons

### Motion Preferences

```css
@media (prefers-reduced-motion: reduce) {
  * {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}
```

---

## Animation Specifications

### Timing Functions

```css
--ease-out: cubic-bezier(0, 0, 0.2, 1);     /* Entry animations */
--ease-in: cubic-bezier(0.4, 0, 1, 1);      /* Exit animations */
--ease-in-out: cubic-bezier(0.4, 0, 0.2, 1); /* Bidirectional */
```

### Duration Guidelines

```css
--duration-instant: 100ms;   /* Color changes, opacity */
--duration-fast: 150ms;      /* Hover states, focus */
--duration-normal: 250ms;    /* Transitions, reveals */
--duration-slow: 400ms;      /* Page transitions, modals */
--duration-data-update: 800ms; /* Gauge animations, chart updates */
```

### Micro-Interactions

**Hover State (Buttons, Cards)**
```css
transition: background 150ms ease-out, border-color 150ms ease-out;
```

**Data Update (Gauges, Metrics)**
```css
transition: transform 800ms ease-out, color 400ms ease-out;
```

**Modal/Drawer Entry**
```css
/* Fade in + slide up */
opacity: 0 → 1 (250ms ease-out)
transform: translateY(20px) → translateY(0) (250ms ease-out)
```

**Sequential Card Reveal (Dashboard Load)**
```css
/* Stagger delay: 50ms per card */
Card 1: delay 0ms
Card 2: delay 50ms
Card 3: delay 100ms
Card 4: delay 150ms
```

---

## Icon System

**Icon Library:** Material Icons (Outlined variant)
**Size Scale:**
- Small: 16px (inline icons, badges)
- Medium: 24px (buttons, navigation)
- Large: 32px (card headers, feature icons)
- Hero: 48px (empty states, onboarding)

**Color Usage:**
- Primary: var(--text-primary) for active/default states
- Secondary: var(--text-secondary) for inactive states
- Accent: Dynamic AQI colors for status indicators

**Common Icons:**
- Dashboard: dashboard_outlined
- Historical: timeline_outlined
- Devices: sensors_outlined
- Settings: settings_outlined
- Alert: notification_important_outlined
- Filter: filter_list_outlined
- Export: download_outlined
- Refresh: refresh_outlined

---

## Quick Reference: Design Tokens

```css
/* Copy-paste ready variables */
:root {
  /* AQI Colors */
  --aqi-good: #00E400;
  --aqi-moderate: #FFFF00;
  --aqi-usg: #FF7E00;
  --aqi-unhealthy: #FF0000;
  --aqi-very-unhealthy: #8F3F97;
  --aqi-hazardous: #7E0023;

  /* Backgrounds */
  --bg-primary: #0A0E14;
  --bg-secondary: #1A1F2E;
  --bg-tertiary: #242B3D;
  --bg-hover: #2E3548;

  /* Borders */
  --border-primary: #3D4556;
  --border-secondary: #4E5566;
  --border-accent: #5E6576;

  /* Text */
  --text-primary: #E8EAED;
  --text-secondary: #A8AAAD;
  --text-tertiary: #6C6E71;
  --text-inverse: #0A0E14;

  /* Accents */
  --accent-primary: #00BCD4;
  --accent-info: #2196F3;
  --accent-success: #00E400;
  --accent-warning: #FF7E00;
  --accent-error: #FF0000;

  /* Typography */
  --font-primary: 'Space Grotesk', 'Arial', sans-serif;
  --font-mono: 'Roboto Mono', 'Courier New', monospace;

  /* Spacing */
  --space-xs: 4px;
  --space-sm: 8px;
  --space-md: 12px;
  --space-lg: 16px;
  --space-xl: 24px;
  --space-2xl: 32px;
  --space-3xl: 48px;
  --space-4xl: 64px;

  /* Animations */
  --duration-fast: 150ms;
  --duration-normal: 250ms;
  --duration-slow: 400ms;
  --ease-out: cubic-bezier(0, 0, 0.2, 1);
}
```

---

**End of Design System Document**
