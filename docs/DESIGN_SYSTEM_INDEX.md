# Air Quality Dashboard Design System Index

**Project:** Air Quality Measure Server
**Design Focus:** Rectangular/Brutalist UI for 14-metric monitoring dashboard
**Research Date:** February 16, 2026
**Status:** Complete & Ready for Implementation

---

## Quick Navigation

**First Time Here?** Start with: **DESIGN_QUICK_REFERENCE.txt** (2-minute read)

**Need Details?** Read: **dashboard-design-guide.md** (Complete specification)

**Implementing?** Use: **mui-implementation.md** + **design-tokens.json**

**Need Context?** Review: **DESIGN_RESEARCH_SUMMARY.md** (Research findings)

---

## Document Overview

### 1. DESIGN_QUICK_REFERENCE.txt ⭐ START HERE
**Size:** 15KB | **Read Time:** 2-5 min
**Purpose:** One-page visual reference guide with all key decisions

**Contains:**
- Design philosophy (rectangular brutalism)
- Color palette (AQI standard + neutrals)
- Typography hierarchy
- 8px grid spacing system
- Component patterns (cards, buttons, badges)
- Responsive layout (14 metrics)
- Material-UI code snippets
- Testing checklist

**Best For:** Quick lookup, design reviews, onboarding new team members

---

### 2. dashboard-design-guide.md 📋 COMPLETE SPEC
**Size:** 13KB | **Lines:** 366 | **Read Time:** 15-20 min
**Purpose:** Comprehensive design system specification (10 sections)

**Contains:**
- Section 1: Design Philosophy (rectangular brutalism rationale)
- Section 2: Complete Color Palette (AQI + neutrals)
- Section 3: Typography (Roboto + Open Sans hierarchy)
- Section 4: Layout Patterns (8px grid system)
- Section 5: Component Design (cards, charts, buttons, badges)
- Section 6: Data Visualization Best Practices
- Section 7: Dark Mode vs Light Mode (recommendation + rationale)
- Section 8: Real-World Dashboard Examples
- Section 9: Implementation Checklist (Material-UI patterns)
- Section 10: Design Tokens (CSS variables)

**Use Cases:**
- Design approval meetings (share with stakeholders)
- Component development reference
- Onboarding designers/developers
- Design system documentation

---

### 3. design-tokens.json 🎨 EXPORTABLE DATA
**Size:** 2.5KB | **Lines:** 130
**Purpose:** Machine-readable design tokens for tools/code

**Contains:**
```json
{
  "colors": {
    "aqi": { "good": "#00E400", ... },
    "lightMode": { ... },
    "darkMode": { ... }
  },
  "typography": { ... },
  "spacing": { "xs": 8, "sm": 16, "md": 24, ... },
  "components": { ... },
  "grid": { ... },
  "breakpoints": { ... }
}
```

**Use Cases:**
- Import into Figma as design tokens
- CSS custom properties (`:root { --color-aqi-good: ... }`)
- Material-UI theme configuration
- Design system documentation

**How to Use:**
```jsx
// In Material-UI theme
import tokens from 'design-tokens.json';

createTheme({
  palette: {
    primary: { main: tokens.colors.semantic.primary }
  }
});
```

---

### 4. mui-implementation.md 💻 CODE REFERENCE
**Size:** 11KB | **Lines:** 507 | **Read Time:** 10-15 min
**Purpose:** Ready-to-use Material-UI code patterns & examples

**Contains:**
- Complete theme configuration (dark/light)
- MetricCard component (copy-paste ready)
- ChartCard component (with Recharts)
- StatusBadge component
- Dashboard Grid layout (responsive)
- Spacing reference table
- Typography variants
- Dark mode toggle implementation
- Responsive breakpoints guide
- Color helper functions
- Performance optimization patterns
- Build-time font loading

**Use Cases:**
- Component development (copy code snippets)
- Theme setup in new projects
- Team code standards reference
- Architecture decisions documentation

---

### 5. DESIGN_RESEARCH_SUMMARY.md 🔬 RESEARCH BASIS
**Size:** 11KB | **Lines:** 305 | **Read Time:** 10 min
**Purpose:** Research findings & decision rationale

**Contains:**
- Executive Summary
- Key Findings (6 major research areas)
- Color Palette Strategy
- Typography Rationale
- Layout System Justification
- Component Patterns
- Dark Mode Recommendation (with technical specs)
- Chart Integration Guidelines
- Responsive Bento Grid Layout
- Button & Control Design
- Implementation Path (4 phases)
- Unresolved Questions
- References & Citations (40+ sources)

**Use Cases:**
- Stakeholder alignment (explains "why" behind decisions)
- Design review discussions (backup your choices with research)
- Architecture decisions documentation
- Design system governance
- Team education on modern dashboard design

---

## Design System at a Glance

### Philosophy
Rectangular/brutalist aesthetic emphasizing **transparency, function, and data clarity** over decoration. Resonates with professional audiences (building managers, environmental monitoring).

### Color Palette (AQI Standard)
| Status | Hex | Usage |
|--------|-----|-------|
| Good | `#00E400` | Primary data accent |
| Moderate | `#FFFF00` | Secondary accent |
| Unhealthy (Sensitive) | `#FF7E00` | Alert accent |
| Unhealthy | `#FF0000` | Warning accent |
| Very Unhealthy | `#8F3F97` | Critical accent |
| Hazardous | `#7E0023` | Severe accent |

**Neutrals (Dark Mode Recommended):**
- Background: `#121212`, Text: `#E8E8E8`, Border: `#2C2C2C`

### Typography
- **Font:** Roboto (primary), Open Sans (secondary)
- **Metric Value:** 28px / 700 Bold ⭐
- **Headers:** 24px / 600 SemiBold
- **Body:** 14px / 400 Regular
- **Constraint:** Max 2 fonts per page

### Layout
- **Grid System:** 8px (multiples only)
- **Card Padding:** 24px (internal)
- **Card Gaps:** 16px (between cards)
- **Card Style:** 0px border-radius (rectangular), 1px border
- **Spacing Rule:** Internal ≤ External (proximity grouping)

### Component Patterns
- **Metric Card:** Label + Value (AQI color) + Status + Trend
- **Chart Card:** Rectangular container with line/bar charts
- **Status Badge:** Uppercase with colored background
- **Buttons:** Rectangular, minimal shadow, dark on hover

### Responsive Breakpoints
- **Mobile (480px):** 1-2 col stacked
- **Tablet (768px):** 2 col layout
- **Desktop (960px+):** 3-4 col layout

---

## Implementation Roadmap

### Phase 1: Foundation (Week 1)
- [ ] Export `design-tokens.json` to design tools
- [ ] Create Material-UI theme from tokens
- [ ] Load Google Fonts (Roboto, Open Sans)
- [ ] Review files with design stakeholders

### Phase 2: Components (Week 2-3)
- [ ] Build MetricCard component
- [ ] Build ChartCard component (with Recharts)
- [ ] Build StatusBadge component
- [ ] Implement dark/light mode toggle
- [ ] Test responsive breakpoints

### Phase 3: Dashboard Assembly (Week 4)
- [ ] Layout 14 metrics using Grid system
- [ ] Connect to FastAPI endpoint
- [ ] Add real-time WebSocket updates
- [ ] Test on target devices

### Phase 4: Polish & Deploy (Week 5)
- [ ] Verify WCAG contrast (AA/AAA)
- [ ] Performance optimization (lazy load, memoization)
- [ ] Cross-browser testing
- [ ] Component API documentation

---

## Key Design Decisions (With Research Backing)

### ✅ Dark Mode Recommended (Not Default Light)
**Why:** Reduces eye strain for 24/7 monitoring, improves focus, better for small text (12-14px). Professional monitoring tools (Datadog, InfluxDB) default to dark.

**Spec:**
- Background: `#121212` (not pure black)
- Text: `#E8E8E8` (not pure white)
- Contrast: 13.4:1 (exceeds WCAG AAA)

### ✅ Rectangular Cards (border-radius: 0)
**Why:** Visual representation of brutalist aesthetic. Communicates mechanical precision, transparency, and functional design—aligned with professional monitoring audience.

### ✅ 8px Grid System (Not ad-hoc spacing)
**Why:** Industry standard (Google, Apple endorse). Scales perfectly across devices. Streamlines designer-developer communication.

### ✅ Roboto Typography
**Why:** Industry standard for dashboards. Clean mechanical feel. Tabular figures (aligned numerals for metrics). Highly readable at 12-14px small sizes.

### ✅ AQI Colors for Data Points Only (Not Backgrounds)
**Why:** Prevents color fatigue. Maintains focus on data. Allows neutral backgrounds to reduce cognitive load in 24/7 monitoring scenarios.

### ✅ Material-UI Component Library
**Why:** Production-ready, accessibility-built-in, extensive documentation, Large ecosystem. Rectangular design fits MUI's customization model.

---

## Common Questions & Answers

**Q: Why rectangular (0 border-radius)?**
A: Brutalist aesthetic communicates honest, mechanical, transparent design—values that resonate with technical monitoring audiences. No decoration, all function.

**Q: Why dark mode?**
A: Reduces eye strain for 24/7 monitoring operators. Research shows dark backgrounds improve focus and reduce glare (especially critical at 12-14px text sizes).

**Q: Can we use light mode?**
A: Yes, provided as toggle. Store preference in localStorage. Light mode is better for print/office environments.

**Q: What if we have more/fewer than 14 metrics?**
A: The bento grid scales. Adjust card sizes: Large (2-col), Medium (1-col), Small (0.5-col). The spacing/grid system remains constant.

**Q: Is this mobile-friendly?**
A: Yes, responsive grid adapts: Mobile (1-2 col stacked) → Tablet (2-col) → Desktop (3-4 col). Current spec prioritizes desktop; mobile can be simplified.

**Q: Do we need to follow all spacing exactly?**
A: Yes. 8px grid system is non-negotiable for consistency. All spacing: 8, 16, 24, 32, 40, 48 px multiples. Deviations create visual chaos.

**Q: Can we add animations?**
A: Minimal. Recommend instant-render for metric updates (professional monitoring pattern). No gratuitous animations (increases cognitive load).

---

## File Dependencies & Reading Order

```
START
  ↓
DESIGN_QUICK_REFERENCE.txt (2 min overview)
  ├─→ dashboard-design-guide.md (full spec details)
  ├─→ design-tokens.json (export to tools)
  └─→ mui-implementation.md (start coding)
       ↓
DESIGN_RESEARCH_SUMMARY.md (understand the "why")
```

---

## Unresolved Questions for Stakeholders

Before starting implementation, confirm answers to:

1. **Mobile priority?** Current spec is desktop-first. Simplified mobile layout possible.
2. **Animation budget?** Instant-render (recommended) or animated transitions?
3. **Threshold alerts?** Border color change + badge (recommended) or background highlight?
4. **Timezone?** Display in building timezone or UTC? (Critical for backend)
5. **Print support?** Light mode only for printing, or dark mode print-friendly CSS?
6. **WCAG level?** Minimum AA (we exceed) or AAA (dark mode: 13.4:1)?

---

## Design Tokens Quick Export

**For Figma:**
1. Open Figma → Settings → Libraries
2. Upload `design-tokens.json` as shared library
3. Components auto-populate tokens

**For CSS:**
```css
:root {
  --color-aqi-good: #00E400;
  --color-aqi-moderate: #FFFF00;
  --color-text-primary: #E8E8E8;
  --color-bg-card: #121212;
  --space-sm: 16px;
  --space-md: 24px;
  --font-roboto: 'Roboto', sans-serif;
}
```

**For Material-UI:**
```jsx
import tokens from './design-tokens.json';
const theme = createTheme({ palette: tokens.colors });
```

---

## Research & Citations

**Primary Sources (40+ authoritative sources):**
- AQI Standards: aqicn.org, EPA (US)
- Material-UI: mui.com, LogRocket blog
- Grid Systems: spec.fm, Apple, Google
- Typography: fonts.google.com, Nightingale, Datafloq
- Dark Mode: Datadog, qodequay.com, 2025 UX standards
- Brutalism: downgraf.com, Muzli Blog, design trends 2024-2026

---

## Support & Questions

**For implementation questions:** See `mui-implementation.md`
**For design questions:** See `dashboard-design-guide.md`
**For research rationale:** See `DESIGN_RESEARCH_SUMMARY.md`
**For quick lookup:** See `DESIGN_QUICK_REFERENCE.txt`
**For code tokens:** Use `design-tokens.json`

---

**Created:** February 16, 2026
**Status:** Complete & Ready for Implementation
**Next Step:** Stakeholder review → Component development

