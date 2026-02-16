# Air Quality Monitoring System - Design Guidelines

## Design Philosophy

The Air Quality Monitoring System follows a **Brutalist/Rectangular Aesthetic** - a design approach characterized by pure geometric forms, sharp edges, and functional clarity. This design language reflects the precision and seriousness of environmental monitoring.

### Core Principles

1. **Zero Border Radius** - All interface elements use `border-radius: 0`. No rounded corners anywhere.
2. **Geometric Purity** - Rectangular forms, sharp edges, clean lines
3. **Data-First Design** - Visual hierarchy prioritizes critical information
4. **Industrial Clarity** - Professional, technical, no-nonsense interface
5. **Functional Minimalism** - Every element serves a purpose
6. **High Contrast** - Maximum readability for data-intensive displays

### Design Influences

- Industrial monitoring dashboards (Grafana, Datadog)
- Brutalist architecture and web design
- Environmental tech aesthetics
- Scientific instrumentation interfaces

---

## Color Palette

### Primary Colors

```css
/* Primary Brand Color - Tech Blue */
--color-primary: #0066CC;
--color-primary-dark: #004C99;
--color-primary-light: #3385D6;

/* Secondary Brand Color - Industrial Gray */
--color-secondary: #2C3E50;
--color-secondary-dark: #1A252F;
--color-secondary-light: #34495E;

/* Accent Color - Alert Orange */
--color-accent: #E67E22;
```

### AQI Level Colors (EPA Standards)

Based on official EPA AQI color standards:

```css
/* AQI Level 1: Good (0-50) */
--aqi-good: #00E400;
--aqi-good-bg: #D4EDDA;
--aqi-good-text: #155724;

/* AQI Level 2: Moderate (51-100) */
--aqi-moderate: #FFFF00;
--aqi-moderate-bg: #FFF3CD;
--aqi-moderate-text: #856404;

/* AQI Level 3: Unhealthy for Sensitive Groups (101-150) */
--aqi-usg: #FF7E00;
--aqi-usg-bg: #FFE5CC;
--aqi-usg-text: #CC6500;

/* AQI Level 4: Unhealthy (151-200) */
--aqi-unhealthy: #FF0000;
--aqi-unhealthy-bg: #F8D7DA;
--aqi-unhealthy-text: #721C24;

/* AQI Level 5: Very Unhealthy (201-300) */
--aqi-very-unhealthy: #8F3F97;
--aqi-very-unhealthy-bg: #E6CCE8;
--aqi-very-unhealthy-text: #5A1F61;

/* AQI Level 6: Hazardous (301+) */
--aqi-hazardous: #7E0023;
--aqi-hazardous-bg: #D4C4C9;
--aqi-hazardous-text: #4A0015;
```

### Background Colors

```css
/* Light Mode */
--bg-primary: #FFFFFF;
--bg-secondary: #F5F7FA;
--bg-tertiary: #E8ECF1;
--bg-card: #FFFFFF;

/* Dark Mode */
--bg-primary-dark: #0F1419;
--bg-secondary-dark: #1C2127;
--bg-tertiary-dark: #2C333A;
--bg-card-dark: #1C2127;
```

### Text Colors

```css
/* Light Mode */
--text-primary: #1A1A1A;
--text-secondary: #4A5568;
--text-tertiary: #718096;
--text-inverse: #FFFFFF;

/* Dark Mode */
--text-primary-dark: #F7FAFC;
--text-secondary-dark: #CBD5E0;
--text-tertiary-dark: #A0AEC0;
--text-inverse-dark: #1A1A1A;
```

### Border & Divider Colors

```css
/* Light Mode */
--border-primary: #CBD5E0;
--border-secondary: #E2E8F0;
--border-strong: #2D3748;

/* Dark Mode */
--border-primary-dark: #4A5568;
--border-secondary-dark: #2D3748;
--border-strong-dark: #718096;
```

### Status & Semantic Colors

```css
/* Success */
--color-success: #28A745;
--color-success-bg: #D4EDDA;

/* Warning */
--color-warning: #FFC107;
--color-warning-bg: #FFF3CD;

/* Error */
--color-error: #DC3545;
--color-error-bg: #F8D7DA;

/* Info */
--color-info: #17A2B8;
--color-info-bg: #D1ECF1;
```

---

## Typography

### Font Family

We use **IBM Plex Sans** and **IBM Plex Mono** - professional, technical typefaces with excellent Vietnamese character support and strong geometric foundation.

```css
/* Primary Font - Sans Serif */
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@300;400;500;600;700&display=swap');

/* Monospace Font - For Metrics & Code */
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&display=swap');

--font-primary: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
--font-mono: 'IBM Plex Mono', 'Courier New', monospace;
```

**Why IBM Plex?**
- Full Vietnamese diacritical mark support (ă, â, đ, ê, ô, ơ, ư)
- Geometric, technical aesthetic matching brutalist design
- Excellent readability for data-intensive interfaces
- Professional, industrial character
- Avoids overused fonts like Inter/Poppins

### Font Sizes

```css
/* Display Sizes */
--text-display-xl: 64px;  /* Hero numbers, major KPIs */
--text-display-lg: 48px;  /* Large metric displays */
--text-display-md: 36px;  /* Section headers */

/* Heading Sizes */
--text-h1: 32px;  /* Page titles */
--text-h2: 28px;  /* Major sections */
--text-h3: 24px;  /* Card headers */
--text-h4: 20px;  /* Subsection headers */
--text-h5: 18px;  /* Component headers */
--text-h6: 16px;  /* Small headers */

/* Body Sizes */
--text-lg: 18px;  /* Large body text */
--text-base: 16px;  /* Default body text */
--text-sm: 14px;  /* Small text, labels */
--text-xs: 12px;  /* Captions, metadata */

/* Metric Display */
--text-metric-xl: 56px;  /* Primary dashboard metrics */
--text-metric-lg: 40px;  /* Secondary metrics */
--text-metric-md: 32px;  /* Card metrics */
--text-metric-sm: 24px;  /* Inline metrics */
```

### Font Weights

```css
--font-light: 300;   /* Use sparingly for large text */
--font-regular: 400; /* Body text, labels */
--font-medium: 500;  /* Emphasis, buttons */
--font-semibold: 600; /* Headings, important data */
--font-bold: 700;    /* Strong emphasis, critical alerts */
```

### Line Heights

```css
--line-height-tight: 1.2;   /* Headings, display text */
--line-height-normal: 1.5;  /* Body text */
--line-height-relaxed: 1.6; /* Long-form content */
--line-height-loose: 2.0;   /* Spacious layouts */
```

### Letter Spacing

```css
--tracking-tight: -0.02em;  /* Large display text */
--tracking-normal: 0;       /* Default */
--tracking-wide: 0.05em;    /* Labels, small caps */
--tracking-wider: 0.1em;    /* Section headers */
```

---

## Spacing & Grid System

### Base Unit: 8px Grid

All spacing follows an 8px baseline grid for consistency and rhythm.

```css
--space-1: 4px;   /* 0.5 unit - Micro spacing */
--space-2: 8px;   /* 1 unit - Base unit */
--space-3: 12px;  /* 1.5 units - Compact spacing */
--space-4: 16px;  /* 2 units - Default spacing */
--space-5: 20px;  /* 2.5 units - Medium spacing */
--space-6: 24px;  /* 3 units - Large spacing */
--space-8: 32px;  /* 4 units - Extra large */
--space-10: 40px; /* 5 units - Section spacing */
--space-12: 48px; /* 6 units - Major sections */
--space-16: 64px; /* 8 units - Page sections */
--space-20: 80px; /* 10 units - Hero sections */
```

### Component Spacing

```css
/* Card Padding */
--card-padding-sm: 16px;
--card-padding-md: 24px;
--card-padding-lg: 32px;

/* Container Margins */
--container-padding: 24px;
--container-max-width: 1600px;

/* Element Gaps */
--gap-xs: 8px;
--gap-sm: 12px;
--gap-md: 16px;
--gap-lg: 24px;
--gap-xl: 32px;
```

### Layout Grid

```css
/* Desktop Grid */
--grid-columns: 12;
--grid-gap: 24px;

/* Responsive Containers */
--container-sm: 640px;
--container-md: 768px;
--container-lg: 1024px;
--container-xl: 1280px;
--container-2xl: 1600px;
```

---

## Component Specifications

### Cards (Rectangular, Zero Radius)

All cards follow strict rectangular geometry:

```css
.card {
  background: var(--bg-card);
  border: 2px solid var(--border-primary);
  border-radius: 0; /* CRITICAL: Zero border radius */
  padding: var(--card-padding-md);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.card:hover {
  border-color: var(--color-primary);
  box-shadow: 0 4px 16px rgba(0, 102, 204, 0.12);
}

/* Card Header */
.card-header {
  border-bottom: 2px solid var(--border-secondary);
  padding-bottom: var(--space-4);
  margin-bottom: var(--space-6);
}

/* Metric Cards */
.metric-card {
  background: var(--bg-card);
  border: 2px solid var(--border-primary);
  border-radius: 0;
  padding: var(--space-6);
  min-height: 160px;
}

/* AQI Cards (Color-Coded) */
.aqi-card--good {
  border-left: 8px solid var(--aqi-good);
  background: var(--aqi-good-bg);
}

.aqi-card--moderate {
  border-left: 8px solid var(--aqi-moderate);
  background: var(--aqi-moderate-bg);
}

/* Continue pattern for all AQI levels */
```

### Buttons (Sharp, Rectangular)

```css
.button {
  border-radius: 0; /* Zero radius */
  padding: 12px 24px;
  font-family: var(--font-primary);
  font-size: var(--text-base);
  font-weight: var(--font-medium);
  border: 2px solid transparent;
  cursor: pointer;
  transition: all 0.2s ease;
}

/* Primary Button */
.button--primary {
  background: var(--color-primary);
  color: var(--text-inverse);
  border-color: var(--color-primary);
}

.button--primary:hover {
  background: var(--color-primary-dark);
  border-color: var(--color-primary-dark);
}

/* Secondary Button */
.button--secondary {
  background: transparent;
  color: var(--color-primary);
  border-color: var(--color-primary);
}

.button--secondary:hover {
  background: var(--color-primary);
  color: var(--text-inverse);
}

/* Icon Button (Square) */
.button--icon {
  width: 40px;
  height: 40px;
  padding: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}
```

### Input Fields (Rectangular)

```css
.input {
  border-radius: 0; /* Zero radius */
  border: 2px solid var(--border-primary);
  padding: 12px 16px;
  font-family: var(--font-primary);
  font-size: var(--text-base);
  background: var(--bg-primary);
  color: var(--text-primary);
  transition: border-color 0.2s ease;
}

.input:focus {
  outline: none;
  border-color: var(--color-primary);
  box-shadow: 0 0 0 3px rgba(0, 102, 204, 0.1);
}

.input::placeholder {
  color: var(--text-tertiary);
}

/* Date Range Picker */
.date-picker {
  border-radius: 0;
  border: 2px solid var(--border-primary);
}
```

### Charts & Visualizations

```css
/* Chart Container */
.chart-container {
  background: var(--bg-card);
  border: 2px solid var(--border-primary);
  border-radius: 0;
  padding: var(--space-6);
}

/* Chart Styling (Recharts) */
/* Use rectangular bars, sharp lines, no curve */
.recharts-cartesian-grid-horizontal line,
.recharts-cartesian-grid-vertical line {
  stroke: var(--border-secondary);
  stroke-width: 1px;
}

.recharts-line {
  stroke-width: 2px; /* Sharp, visible lines */
}

.recharts-bar {
  /* Rectangular bars only */
}

/* AQI Gauge (Rectangular, not circular) */
.aqi-gauge {
  display: flex;
  height: 40px;
  border: 2px solid var(--border-primary);
  border-radius: 0;
  overflow: hidden;
}

.aqi-gauge__segment {
  flex: 1;
  border-right: 1px solid var(--border-primary);
}

.aqi-gauge__indicator {
  width: 4px;
  height: 100%;
  background: var(--text-primary);
  position: absolute;
}
```

### Alert Banners (Rectangular)

```css
.alert {
  border-radius: 0;
  border-left: 6px solid;
  padding: var(--space-4) var(--space-6);
  display: flex;
  align-items: flex-start;
  gap: var(--gap-md);
}

.alert--error {
  background: var(--color-error-bg);
  border-color: var(--color-error);
  color: var(--text-primary);
}

.alert--warning {
  background: var(--color-warning-bg);
  border-color: var(--color-warning);
}

.alert--info {
  background: var(--color-info-bg);
  border-color: var(--color-info);
}

.alert--success {
  background: var(--color-success-bg);
  border-color: var(--color-success);
}
```

### Data Tables

```css
.table {
  width: 100%;
  border-collapse: collapse;
  border: 2px solid var(--border-primary);
  border-radius: 0;
}

.table thead {
  background: var(--bg-secondary);
  border-bottom: 2px solid var(--border-primary);
}

.table th {
  padding: var(--space-4) var(--space-6);
  text-align: left;
  font-weight: var(--font-semibold);
  font-size: var(--text-sm);
  text-transform: uppercase;
  letter-spacing: var(--tracking-wide);
  color: var(--text-secondary);
}

.table td {
  padding: var(--space-4) var(--space-6);
  border-bottom: 1px solid var(--border-secondary);
}

.table tbody tr:hover {
  background: var(--bg-tertiary);
}

/* Monospace for numeric data */
.table .numeric {
  font-family: var(--font-mono);
  font-size: var(--text-sm);
  text-align: right;
}
```

---

## Layout Patterns

### Dashboard Grid Structure

```
┌─────────────────────────────────────────────────────────┐
│ Header (Logo, Title, AQI Standard Selector)            │
├─────────────────────────────────────────────────────────┤
│ KPI Cards (6 columns)                                  │
│ ┌──────┬──────┬──────┬──────┬──────┬──────┐          │
│ │PM2.5 │ PM10 │ NO2  │  CO  │  O3  │  SO2 │          │
│ └──────┴──────┴──────┴──────┴──────┴──────┘          │
├─────────────────────────────────────────────────────────┤
│ Content Area (8 cols)         │ Sidebar (4 cols)      │
│ ┌─────────────────────────┐   │ ┌──────────────────┐ │
│ │ Real-Time Chart         │   │ │ Alert Panel      │ │
│ │                         │   │ │                  │ │
│ │                         │   │ └──────────────────┘ │
│ └─────────────────────────┘   │ ┌──────────────────┐ │
│ ┌─────────────────────────┐   │ │ Sensor List      │ │
│ │ Sensor Map/Grid         │   │ │ (Virtual Scroll) │ │
│ │                         │   │ │                  │ │
│ └─────────────────────────┘   │ └──────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### Responsive Breakpoints

```css
/* Mobile First Approach */

/* Extra Small (Mobile) */
@media (min-width: 320px) {
  /* Single column layout */
  /* Stack all cards vertically */
}

/* Small (Large Mobile) */
@media (min-width: 640px) {
  /* 2 column grid for KPI cards */
}

/* Medium (Tablet) */
@media (min-width: 768px) {
  /* 3 column grid for KPI cards */
  /* Side-by-side chart and sidebar */
}

/* Large (Desktop) */
@media (min-width: 1024px) {
  /* 6 column grid for KPI cards */
  /* Full dashboard layout */
}

/* Extra Large (Wide Desktop) */
@media (min-width: 1280px) {
  /* Maximum width container */
  /* Optimal spacing */
}
```

### Sensor List Layout (Virtual Scrolling)

```css
.sensor-list {
  height: 600px;
  overflow-y: auto;
  border: 2px solid var(--border-primary);
  border-radius: 0;
}

.sensor-item {
  padding: var(--space-4);
  border-bottom: 1px solid var(--border-secondary);
  display: grid;
  grid-template-columns: 48px 1fr auto auto;
  gap: var(--gap-md);
  align-items: center;
}

.sensor-item:hover {
  background: var(--bg-tertiary);
}

/* Status Indicator (Square) */
.sensor-status {
  width: 12px;
  height: 12px;
  border-radius: 0; /* Square, not circle */
  background: var(--aqi-good);
}

.sensor-status--offline {
  background: var(--color-error);
}
```

---

## Animation & Transitions

### Timing Functions

```css
--ease-in: cubic-bezier(0.4, 0, 1, 1);
--ease-out: cubic-bezier(0, 0, 0.2, 1);
--ease-in-out: cubic-bezier(0.4, 0, 0.2, 1);
--ease-sharp: cubic-bezier(0.4, 0, 0.6, 1);
```

### Transition Durations

```css
--duration-instant: 100ms;
--duration-fast: 200ms;
--duration-normal: 300ms;
--duration-slow: 500ms;
```

### Common Transitions

```css
/* Hover States */
.interactive-element {
  transition: all var(--duration-fast) var(--ease-out);
}

/* Border Color Changes */
.bordered-element {
  transition: border-color var(--duration-fast) var(--ease-out);
}

/* Background Changes */
.bg-element {
  transition: background-color var(--duration-normal) var(--ease-in-out);
}

/* Chart Animations */
.chart-line {
  animation: drawLine 1s var(--ease-out) forwards;
}

@keyframes drawLine {
  from {
    stroke-dashoffset: 1000;
  }
  to {
    stroke-dashoffset: 0;
  }
}

/* Data Loading Pulse */
@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.loading-skeleton {
  animation: pulse 1.5s var(--ease-in-out) infinite;
}
```

### Motion Preferences

```css
/* Respect reduced motion preferences */
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

---

## Accessibility (WCAG 2.1 AA)

### Color Contrast Requirements

All text must meet WCAG 2.1 AA standards:
- Normal text (< 18px): 4.5:1 contrast ratio
- Large text (≥ 18px): 3:1 contrast ratio
- UI components: 3:1 contrast ratio

**Tested Combinations:**
- `#1A1A1A` on `#FFFFFF` = 16.1:1 ✓
- `#4A5568` on `#FFFFFF` = 7.8:1 ✓
- `#0066CC` on `#FFFFFF` = 4.6:1 ✓

### Touch Targets

```css
/* Minimum 44x44px for mobile touch targets */
.button, .input, .clickable {
  min-width: 44px;
  min-height: 44px;
}
```

### Focus States

```css
/* Visible focus indicators */
:focus {
  outline: 3px solid var(--color-primary);
  outline-offset: 2px;
}

/* Skip to content link */
.skip-link {
  position: absolute;
  top: -40px;
  left: 0;
  background: var(--color-primary);
  color: var(--text-inverse);
  padding: var(--space-2) var(--space-4);
  z-index: 100;
}

.skip-link:focus {
  top: 0;
}
```

### Screen Reader Support

```html
<!-- Semantic HTML -->
<header role="banner">
<nav role="navigation" aria-label="Main">
<main role="main">
<aside role="complementary">

<!-- ARIA Labels -->
<button aria-label="Export data as CSV">
<div role="alert" aria-live="polite">
<input aria-describedby="help-text">
```

### Keyboard Navigation

- All interactive elements must be keyboard accessible
- Logical tab order
- Visible focus states
- ESC to close modals/dialogs
- Arrow keys for data table navigation

---

## Dark Mode Support

### Auto-Detection

```css
@media (prefers-color-scheme: dark) {
  :root {
    /* Switch to dark mode variables */
  }
}
```

### Manual Toggle

```css
[data-theme="dark"] {
  --bg-primary: var(--bg-primary-dark);
  --bg-secondary: var(--bg-secondary-dark);
  --bg-tertiary: var(--bg-tertiary-dark);
  --bg-card: var(--bg-card-dark);

  --text-primary: var(--text-primary-dark);
  --text-secondary: var(--text-secondary-dark);
  --text-tertiary: var(--text-tertiary-dark);

  --border-primary: var(--border-primary-dark);
  --border-secondary: var(--border-secondary-dark);
  --border-strong: var(--border-strong-dark);
}
```

### Dark Mode Chart Colors

```css
[data-theme="dark"] {
  /* Adjust chart colors for dark backgrounds */
  --chart-line-1: #60A5FA;
  --chart-line-2: #34D399;
  --chart-line-3: #FBBF24;
  --chart-grid: #374151;
}
```

---

## Logo Design Brief

### Logo Generation Prompt (for AI-Multimodal Skill)

Create a professional logo for "Air Quality Monitoring System" with the following specifications:

**Style:**
- Brutalist/geometric design language
- Strictly rectangular and square shapes only
- No rounded corners or organic curves
- Minimalist, industrial aesthetic
- Professional and technical feel

**Visual Elements:**
- Primary icon: Rectangular shield or monitor shape
- Secondary elements:
  - Geometric air molecules (squares/rectangles in a grid pattern)
  - Layered rectangular bars suggesting air quality levels
  - Abstract rectangular leaf shapes (stylized, angular)
  - Grid pattern suggesting monitoring/measurement

**Color Palette:**
- Primary: Tech Blue (#0066CC)
- Secondary: Industrial Gray (#2C3E50)
- Accent: Clean White (#FFFFFF) or accent shapes in AQI green (#00E400)

**Typography:**
- Main text: "AQMS" or "Air Quality" in IBM Plex Sans Bold
- All caps, wide letter spacing
- Strong, geometric letterforms

**Layout:**
- Square or horizontal rectangular format
- Icon + text combination or icon-only version
- Sharp edges, clean alignment to 8px grid
- High contrast for visibility at all sizes

**Technical Requirements:**
- Vector-ready design
- Works in monochrome (black/white)
- Scalable from 16px (favicon) to large formats
- Rectangular border frame optional

**Mood/Feel:**
- Scientific, precise, trustworthy
- Environmental awareness without being "soft"
- Industrial monitoring, professional
- Data-driven, technical excellence

**Examples of Style (not to copy):**
- Brutalist architecture logos
- Industrial monitoring equipment branding
- Scientific instrumentation companies
- Government environmental agencies with modern redesigns

**Output Format:**
- Square icon version (for app icon)
- Horizontal lockup (icon + text)
- Monochrome version for documents

---

## Material-UI Customization

### Theme Configuration (Remove Border Radius)

```tsx
import { createTheme } from '@mui/material/styles';

const theme = createTheme({
  shape: {
    borderRadius: 0, // CRITICAL: Zero border radius globally
  },
  palette: {
    primary: {
      main: '#0066CC',
      dark: '#004C99',
      light: '#3385D6',
    },
    secondary: {
      main: '#2C3E50',
      dark: '#1A252F',
      light: '#34495E',
    },
    background: {
      default: '#F5F7FA',
      paper: '#FFFFFF',
    },
    text: {
      primary: '#1A1A1A',
      secondary: '#4A5568',
    },
  },
  typography: {
    fontFamily: '"IBM Plex Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
    h1: { fontSize: '32px', fontWeight: 600 },
    h2: { fontSize: '28px', fontWeight: 600 },
    h3: { fontSize: '24px', fontWeight: 600 },
    h4: { fontSize: '20px', fontWeight: 600 },
    h5: { fontSize: '18px', fontWeight: 500 },
    h6: { fontSize: '16px', fontWeight: 500 },
    body1: { fontSize: '16px', lineHeight: 1.5 },
    body2: { fontSize: '14px', lineHeight: 1.5 },
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 0, // Zero radius for buttons
          textTransform: 'none',
          fontWeight: 500,
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 0, // Zero radius for cards
          border: '2px solid #CBD5E0',
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: {
          borderRadius: 0, // Zero radius for paper
        },
      },
    },
    MuiTextField: {
      styleOverrides: {
        root: {
          '& .MuiOutlinedInput-root': {
            borderRadius: 0, // Zero radius for inputs
          },
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: {
          borderRadius: 0, // Zero radius for chips
        },
      },
    },
  },
});

export default theme;
```

---

## Export Functionality Styling

### Export Buttons

```css
.export-actions {
  display: flex;
  gap: var(--gap-md);
}

.export-button {
  border-radius: 0;
  padding: 12px 24px;
  font-weight: var(--font-medium);
  border: 2px solid var(--border-primary);
  background: var(--bg-card);
  cursor: pointer;
}

.export-button--csv {
  border-color: var(--color-success);
  color: var(--color-success);
}

.export-button--json {
  border-color: var(--color-info);
  color: var(--color-info);
}

.export-button--pdf {
  border-color: var(--color-error);
  color: var(--color-error);
}
```

---

## Performance Considerations

### Chart Rendering
- Use `react-window` for virtual scrolling of sensor lists (100-1000 sensors)
- Debounce real-time updates (500ms-1000ms)
- Memoize chart components to prevent unnecessary re-renders
- Limit data points in charts (max 500-1000 points)

### Font Loading
```css
/* Preload critical fonts */
<link rel="preload" href="..." as="font" crossorigin>

/* Font display strategy */
font-display: swap;
```

### Color Coding Performance
- Use CSS classes for AQI colors, not inline styles
- Pre-calculate AQI levels server-side
- Cache color mappings

---

## Component Library Checklist

### Required Components

- [ ] Dashboard Layout (responsive grid)
- [ ] KPI Metric Card
- [ ] Real-time Line Chart
- [ ] AQI Gauge (rectangular bar style)
- [ ] Sensor List Item (virtualized)
- [ ] Alert Banner
- [ ] Data Table (sortable, filterable)
- [ ] Date Range Picker (rectangular)
- [ ] Export Button Group
- [ ] Status Indicator (square, not circle)
- [ ] Loading Skeleton (rectangular)
- [ ] Modal/Dialog (rectangular)
- [ ] Dropdown Menu (rectangular)
- [ ] Search Input (rectangular)

---

## Design Tokens Summary

Copy-paste ready CSS variables:

```css
:root {
  /* Colors */
  --color-primary: #0066CC;
  --color-secondary: #2C3E50;
  --color-accent: #E67E22;

  /* AQI Levels */
  --aqi-good: #00E400;
  --aqi-moderate: #FFFF00;
  --aqi-usg: #FF7E00;
  --aqi-unhealthy: #FF0000;
  --aqi-very-unhealthy: #8F3F97;
  --aqi-hazardous: #7E0023;

  /* Typography */
  --font-primary: 'IBM Plex Sans', sans-serif;
  --font-mono: 'IBM Plex Mono', monospace;
  --text-base: 16px;

  /* Spacing */
  --space-2: 8px;
  --space-4: 16px;
  --space-6: 24px;
  --space-8: 32px;

  /* Borders */
  --border-radius: 0; /* ALWAYS ZERO */
  --border-width: 2px;
  --border-color: #CBD5E0;

  /* Shadows */
  --shadow-sm: 0 2px 8px rgba(0, 0, 0, 0.08);
  --shadow-md: 0 4px 16px rgba(0, 0, 0, 0.12);

  /* Transitions */
  --duration-fast: 200ms;
  --ease-out: cubic-bezier(0, 0, 0.2, 1);
}
```

---

## References

- [EPA AQI Standards](https://www.airnow.gov/aqi/aqi-basics/)
- [AQI Color Scale](https://aqicn.org/scale/)
- [IBM Plex Fonts](https://fonts.google.com/specimen/IBM+Plex+Sans)
- [WCAG 2.1 Guidelines](https://www.w3.org/WAI/WCAG21/quickref/)
- [Material-UI v6 Documentation](https://mui.com/)
- [Recharts Documentation](https://recharts.org/)

---

**Last Updated:** 2026-02-16
**Version:** 1.0.0
**Author:** UI/UX Designer
**Status:** Final
