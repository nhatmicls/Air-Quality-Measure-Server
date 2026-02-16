# Air Quality Dashboard: Rectangular/Brutalist Design Guide

**Purpose:** Design system for 14-metric air quality monitoring dashboard with rectangular aesthetic, Material-UI components, and professional audience (building managers, environmental monitoring).

---

## 1. Design Philosophy: Rectangular Brutalism

**Core Aesthetic:** Raw, bold, grid-structured layouts prioritizing function over decoration. Visible grids, stark contrasts, mechanical feel. Unlike traditional Brutalism (cold/monochromatic), modern Neobrutalism is vibrant and deeply functional.

**Key Characteristics:**
- Bold block layouts with rectangular containment
- Stark contrasts between elements
- Visible grid structures (bento-grid influenced)
- Minimal decoration, "honest" appearance
- Strong typography as primary design element
- Intentional padding/spacing reveals structure

**Why This Works for Monitoring:**
- Transparency/honesty resonates with technical audiences
- High information density without visual clutter
- Clear hierarchy through spacing, not decoration
- Accessibility-first (prioritizes readability over aesthetics)

---

## 2. Color Palette

### AQI Standard (Primary Colors)

| AQI Level | Range | Hex | RGB | Usage |
|-----------|-------|-----|-----|-------|
| Good | 0-50 | `#00E400` | 0, 228, 0 | Primary data point highlight |
| Moderate | 51-100 | `#FFFF00` | 255, 255, 0 | Secondary data point |
| USG | 101-150 | `#FF7E00` | 255, 126, 0 | Alert state |
| Unhealthy | 151-200 | `#FF0000` | 255, 0, 0 | Warning state |
| Very Unhealthy | 201-300 | `#8F3F97` | 143, 63, 151 | Critical state |
| Hazardous | 301+ | `#7E0023` | 126, 0, 35 | Severe warning |

**Implementation:** Use AQI colors only for data points themselves (metric values, trend indicators). Neutralize backgrounds to prevent color fatigue.

### Neutral Base (Rectangular Structure)

**Light Mode:**
- Background: `#FFFFFF` (cards), `#F5F5F5` (page)
- Text: `#1E1E1E` (primary), `#616161` (secondary)
- Borders: `#E0E0E0` (subtle), `#BDBDBD` (emphasis)
- Hover: `#F0F0F0` overlay

**Dark Mode (Recommended for 24/7 monitoring):**
- Background: `#121212` (cards), `#0A0A0A` (page)
- Text: `#E8E8E8` (primary), `#A0A0A0` (secondary)
- Borders: `#2C2C2C` (subtle), `#454545` (emphasis)
- Hover: `#1E1E1E` overlay

**Rationale:** Dark backgrounds reduce eye strain for extended monitoring sessions. Avoid pure black (#000000) to prevent halation; pure white text uses `#E8E8E8` for soft contrast.

---

## 3. Typography

### Font Stack (Google Fonts)

**Primary Font:** Roboto
- Spec: Sans-serif, 6-weight family (Light 300 → Bold 700)
- Use for: Headers, metrics, data labels
- Reason: Industry standard for dashboards; crisp at small sizes; tabular figures built-in

**Secondary Font:** Open Sans
- Use for: Body text, descriptions, labels
- Reason: High x-height; readable at 12-14px; fallback if Roboto unavailable

### Size & Weight Hierarchy

| Element | Size | Weight | Line Height | Example |
|---------|------|--------|-------------|---------|
| Page Title | 32px | 700 Bold | 1.2 | "Air Quality Monitoring" |
| Section Header | 24px | 600 SemiBold | 1.3 | "Today's Metrics" |
| Metric Label | 14px | 500 Medium | 1.5 | "PM2.5 Level" |
| Metric Value | 28px | 700 Bold | 1.0 | "87 µg/m³" |
| Body/Description | 14px | 400 Regular | 1.5 | "Last updated 2 min ago" |
| Helper Text | 12px | 400 Regular | 1.4 | "Updated every 5 min" |
| Status Badge | 12px | 600 SemiBold | 1.0 | "GOOD" |

**Constraint:** Max 2 fonts per page. Roboto + Open Sans only.

---

## 4. Layout Patterns: 8px Grid System

**Foundation:** All spacing/dimensions use multiples of 8px (8, 16, 24, 32, 40, 48, 56, 64, 72, 80...).

### Page Layout

```
┌─────────────────────────────────────────────────────────────┐
│ [16px] Header / Title                           [16px]      │  Row: 16px top/bottom padding
├─────────────────────────────────────────────────────────────┤
│ [16px] Filter Bar (Optional)                    [16px]      │  Compact row
├─────────────────────────────────────────────────────────────┤
│ [16px]                                          [16px]      │
│        [Card] [Card] [Card]                                 │  Grid cards with 16px gaps
│        [Card] [Card] [Card]                                 │
│ [16px]                                          [16px]      │
└─────────────────────────────────────────────────────────────┘
```

**Spacing Rules:**
- Page margins: 16px (mobile), 24px (tablet), 32px (desktop)
- Card gap (horizontal): 16px
- Card gap (vertical): 16px
- Card padding: 24px internal
- Element padding: 8px or 16px (cumulative)

**Internal ≤ External Rule:** If card has 24px internal padding, gap between cards ≥ 24px.

### Card Structure (Rectangular)

```
┌─────────────────────────────────┐
│ [24px] Metric Label    [8px]    │  Header: 24px top, 8px right
│        (14px, 500 weight)       │  Border: 1px solid (light: #E0E0E0, dark: #2C2C2C)
├─────────────────────────────────┤
│                                 │
│ [16px]  87                      │  Metric value centered
│         µg/m³                   │  [28px bold] [12px secondary]
│                                 │
├─────────────────────────────────┤
│ Status: Good  [↓2%] [Chart]     │  Footer: 16px, status + mini chart
│                                 │
└─────────────────────────────────┘
```

**Card Sizing:**
- Min width: 200px (mobile)
- Common widths: 240px, 280px (2-col), 360px (3-col)
- Fixed height: 200px (compact), 280px (detail)
- Border-radius: 0px (pure rectangular aesthetic)
- Border: 1px solid (never thick borders)

---

## 5. Component Design

### Metric Cards (Primary)

**Light Mode:**
- Background: `#FFFFFF`
- Border: 1px `#E0E0E0`
- Value color: Use AQI color (e.g., `#00E400` for Good)
- Shadow: 0px 1px 3px rgba(0,0,0,0.12) (subtle elevation)

**Dark Mode:**
- Background: `#121212`
- Border: 1px `#2C2C2C`
- Value color: AQI color (same)
- Shadow: 0px 1px 3px rgba(0,0,0,0.5)

**Internal Layout:**
- Top section: Label (14px/500), 8px gap
- Middle section: Value (28px/700) centered, 16px top/bottom
- Bottom section: Status indicator (12px/600) + trend (-2%), 8px gap
- All sections: Vertical alignment center

### Chart/Graph Components

**Container:**
- Rectangular, 280px height min
- Border: 1px solid (matching card style)
- Padding: 16px internal
- Background: Inherit from card

**Chart Types (Preferred):**
- Line chart: For time-series trends (PM2.5 over 24h)
- Bar chart: For comparison (current vs. avg)
- Gauge/radial: For single metric status (use sparingly)
- Avoid pie charts (poor readability at small sizes)

**Axis & Labels:**
- Font: Roboto, 11px/400, `#616161` (light) or `#A0A0A0` (dark)
- Grid: Light gray, 0.5px opacity 0.1
- No chart title (use card label instead)

### Buttons (Action Areas)

**Primary Button:**
- Background: `#1E88E5` (blue)
- Text: White, 14px/600, Roboto
- Padding: 12px 24px (8px grid aligned)
- Border-radius: 0px
- Border: 1px solid same color
- Hover: Darken 8%, shadow 0 2px 4px

**Secondary Button:**
- Background: Transparent
- Text: `#1E88E5`, 14px/600
- Padding: 12px 24px
- Border: 1px solid `#1E88E5`
- Hover: Background `#F0F7FF`

**Icon Buttons:**
- Size: 40px × 40px (4×10px)
- Icon: 24px centered
- No border; hover background `#E0E0E0` (light) or `#2C2C2C` (dark)

### Status Badges

**Format:** Uppercase label with colored background

| Status | Background | Text | Example |
|--------|-----------|------|---------|
| Good | `#E8F5E9` | `#2E7D32` | "GOOD" |
| Moderate | `#FFFDE7` | `#F57F17` | "MODERATE" |
| Unhealthy | `#FFEBEE` | `#C62828` | "UNHEALTHY" |

**Padding:** 6px 12px, Border-radius: 2px, Font: 11px/600 Roboto

---

## 6. Data Visualization Best Practices

### Metric Display Priority (Bento Grid Sizing)

**Large (2 cols, 1 row):** Most critical metric (AQI, PM2.5)
**Medium (1 col, 1 row):** Secondary metrics (NO₂, CO)
**Small (1 col, 0.5 row):** Status indicators, mini trends

**Example Layout (14 metrics):**
```
[Large: AQI]           [Large: PM2.5]
[Medium] [Medium]      [Medium] [Medium]
[Small]  [Small]  [Small]  [Small]  [Small]  [Small]
```

### Color Application

- **Background:** Never use AQI colors as card background (causes fatigue)
- **Data Points:** Use AQI colors for metric values, badges, small accents
- **Trends:** Green (↓), Red (↑), Gray (→) for direction indicators
- **Charts:** Use AQI color for active series; gray for reference lines

### Accessibility

- Contrast ratio: 4.5:1 (body text), 3:1 (large text)
- Dark mode text: `#E8E8E8` on `#121212` = 13.4:1 ratio ✓
- Light mode text: `#1E1E1E` on `#FFFFFF` = 17.9:1 ratio ✓
- Do not rely on color alone (always add icons/text)

---

## 7. Dark Mode vs. Light Mode Recommendation

**Recommendation:** Default to **dark mode** for monitoring dashboards.

**Rationale:**
- Reduces eye strain for 24/7 monitoring operators
- Improves focus by lowering background luminance
- Better contrast for small data text (12-14px)
- Professional monitoring systems (Datadog, InfluxDB) use dark defaults
- AQI colors pop better against dark neutrals

**Light Mode Use Cases:**
- Office environments with bright lighting
- Executive summaries (print-friendly)
- Mobile access (user preference)

**Implementation:** Provide toggle in header; remember user preference (localStorage).

---

## 8. Real-World Examples

### Inspired Dashboards

1. **Datadog Dashboards** - Dark backgrounds, rectangular metric cards, heavy use of color-coded status
2. **InfluxDB UI** - Clean rectangular grids, minimal borders, status badges
3. **ThingsBoard** (air quality template) - Card-based layout, real-time updates, color-coded AQI
4. **Carbon Design System** - 8px grid, professional charts, clear hierarchy

---

## 9. Implementation Checklist (Material-UI)

```tsx
// Card Component (Rectangular)
<Paper
  elevation={1}
  sx={{
    p: 3,           // 24px padding (8px grid)
    border: '1px solid #E0E0E0',
    borderRadius: 0, // Rectangular
    minHeight: 200,
    display: 'flex',
    flexDirection: 'column',
    justifyContent: 'space-between'
  }}
/>

// Grid Layout (8px spacing)
<Grid container spacing={2}> {/* spacing={2} = 16px gap */}
  <Grid item xs={12} sm={6} md={4}>
    {/* Metric Card */}
  </Grid>
</Grid>

// Typography
<Typography variant="h5" sx={{ fontFamily: 'Roboto', fontWeight: 600 }}>
  Metric Label
</Typography>
<Typography variant="h3" sx={{ color: '#00E400', fontWeight: 700 }}>
  87
</Typography>
```

---

## 10. Design Tokens (CSS Variables)

```css
/* Colors */
--aqi-good: #00E400;
--aqi-moderate: #FFFF00;
--aqi-usg: #FF7E00;
--aqi-unhealthy: #FF0000;
--aqi-vhigh: #8F3F97;
--aqi-hazard: #7E0023;

/* Dark Mode */
--bg-primary: #121212;
--bg-secondary: #1E1E1E;
--text-primary: #E8E8E8;
--text-secondary: #A0A0A0;
--border: #2C2C2C;

/* Spacing (8px grid) */
--space-xs: 8px;
--space-sm: 16px;
--space-md: 24px;
--space-lg: 32px;

/* Typography */
--font-primary: 'Roboto', sans-serif;
--font-size-body: 14px;
--font-size-metric: 28px;
```

---

## Unresolved Questions

1. **Responsive breakpoints:** Are mobile dashboards required? (Recommend: 12-col grid for desktop, 6-col for tablet, 2-col for mobile)
2. **Animation budget:** Should metric updates animate or instant-render? (Recommend: Subtle 0.2s fade for data changes)
3. **Timezone handling:** Display in building timezone or UTC? (Critical for compliance)
4. **Threshold alerts:** Should cards change to alert state visually? (Recommend: Border color change + badge, not background)

---

## References

- [AQI Color Standards](https://aqicn.org/scale/)
- [Material-UI Grid System](https://blog.logrocket.com/mui-grid-system/)
- [Roboto Typography Guide](https://fonts.google.com/specimen/Roboto)
- [8pt Grid System](https://spec.fm/specifics/8-pt-grid)
- [Dark Mode Best Practices 2025](https://www.qodequay.com/dark-mode-dashboards)
- [Brutalism in UI Design](https://www.downgraf.com/inspiration/20-neobrutalism-web-design-examples-that-break-all-the-rules/)
- [Dashboard Design Patterns](https://muz.li/blog/best-dashboard-design-examples-inspirations-for-2026/)
