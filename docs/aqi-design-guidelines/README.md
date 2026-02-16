# AQI Monitoring Dashboard - Design Guidelines

**Version:** 1.0
**Date:** February 16, 2026
**Design Language:** Industrial Angular
**Target Platforms:** Desktop (1920px) + Mobile (375px)

---

## 📋 Table of Contents

1. [Design System](#design-system) - Colors, Typography, Spacing
2. [Components](#components) - Reusable UI components
3. [Wireframes](#wireframes) - Page layouts & structure
4. [Implementation](#implementation) - Code patterns & best practices
5. [Assets](#assets) - Logo & visual assets

---

## 🎨 Design Philosophy

**Industrial Precision**: Rectangular/angular aesthetic emphasizing data clarity, professional monitoring interface for building managers and homeowners. Zero border-radius throughout - sharp, clean edges reinforce technical precision.

**Data-First Hierarchy**: Prioritize scannability, status-at-a-glance, and actionable insights. Color coding follows EPA AQI standards for instant cognitive recognition.

**Accessible Performance**: WCAG 2.1 AA minimum, optimized for real-time data updates, responsive mobile-first implementation.

---

## 📚 Documentation Structure

### [01 - Design System](./01-design-system.md)
Complete design tokens, color palette, typography system, spacing grid, and layout principles.

**Key Topics:**
- EPA AQI 6-tier color scale
- Space Grotesk + Roboto Mono typography
- 4px base grid spacing system
- 12-column responsive grid
- Accessibility standards (WCAG 2.1 AA)

### [02 - Components](./02-components.md)
Detailed specifications for all UI components with code examples.

**Key Topics:**
- Buttons (Primary, Secondary, Icon)
- Cards (Standard, Alert, Status)
- Forms (Inputs, Dropdowns, Toggles)
- Tables (Data tables, sorting, filtering)
- Gauges (Vertical AQI gauge, parameter cards)
- Navigation (Desktop sidebar, Mobile bottom nav)

### [03 - Wireframes](./03-wireframes.md)
Interactive wireframe documentation for all 6 pages with layout specifications.

**Pages Covered:**
- Dashboard (Desktop + Mobile)
- Historical Data
- 3D Floor Map
- Devices Management
- Settings

### [04 - Implementation](./04-implementation.md)
Development guidelines, code patterns, performance optimization, and testing requirements.

**Key Topics:**
- CSS architecture (Custom properties + Utility classes)
- React/TypeScript patterns
- Real-time data handling (WebSocket)
- Performance optimization
- Cross-browser testing

### [05 - Assets](./05-assets.md)
Logo specifications, icon system, and visual asset generation guidelines.

**Key Topics:**
- Logo design concept (Hexagonal mark)
- Icon library (Material Icons Outlined)
- Empty state illustrations
- 3D building model specifications

### [06 - Light Mode](./06-light-mode.md)
Light mode implementation guide with theme toggle functionality.

**Key Topics:**
- Light mode color palette
- Theme toggle button setup
- JavaScript implementation
- LocalStorage persistence
- Testing & troubleshooting
- Complete code templates

---

## 🚀 Quick Start for Developers

### 1. Review Design System
Start with [Design System](./01-design-system.md) to understand color palette, typography, and spacing tokens.

### 2. Explore Wireframes
Review [Wireframes](./03-wireframes.md) to see page layouts and user flows. All wireframes are located in `wireframes/`:

- `index.html` - Desktop Dashboard
- `mobile.html` - Mobile Dashboard
- `historical.html` - Historical Data page
- `3d-map.html` - 3D Floor Map page
- `devices.html` - Devices Management page
- `settings.html` - Settings page

### 3. Reference Components
Use [Components](./02-components.md) for detailed component specifications and code examples.

### 4. Follow Implementation Guide
Check [Implementation](./04-implementation.md) for coding standards and best practices.

---

## 🎯 Design Principles

### Why Rectangular/Angular Design?
1. **Professional Monitoring Aesthetic**: Sharp edges convey precision, technical competence
2. **Data Clarity**: Rectangular cards create clear content boundaries, reduce visual noise
3. **Grid Alignment**: Easier to maintain perfect alignment without border-radius
4. **Industrial Heritage**: References control room interfaces, professional dashboards

### Why Dark Theme Default?
1. **Reduce Eye Strain**: Monitoring dashboards often viewed for extended periods
2. **Data Focus**: Dark backgrounds make colorful AQI indicators pop visually
3. **Professional Context**: Common in control rooms, server monitoring, industrial settings
4. **Energy Efficiency**: OLED displays benefit from dark pixels

### Why Space Grotesk + Roboto Mono?
1. **Geometric Consistency**: Space Grotesk's rectangular letterforms match angular design language
2. **Vietnamese Support**: Excellent diacritic rendering (critical for localization)
3. **Data Legibility**: Roboto Mono ensures numerical alignment in tables/metrics
4. **Modern Technical Feel**: Combination evokes precision instrumentation

---

## 🔧 Tech Stack Integration

This design system is built for:
- **Frontend**: React 18.2+, TypeScript, Vite
- **UI Library**: MUI v6 (Material-UI with custom rectangular theme)
- **State**: Zustand + TanStack Query
- **Charts**: Recharts / ECharts
- **3D**: Three.js for floor map visualization
- **Real-time**: WebSocket for live data updates

See [Implementation Guide](./04-implementation.md) for integration details.

---

## 📊 Key Metrics

- **14 Air Quality Parameters**: CO2, CO, H2S, NH3, CH4, C3H8, O2, O3, SO2, Temp, Humid, PM2.5, PM10, AQI
- **6 EPA AQI Categories**: Good, Moderate, USG, Unhealthy, Very Unhealthy, Hazardous
- **3 Responsive Breakpoints**: Mobile (375px), Tablet (768px), Desktop (1920px)
- **60+ Design Tokens**: Colors, typography, spacing, animations

---

## 🔍 Design System at a Glance

### Color Palette
```css
/* AQI Colors */
--aqi-good: #00E400;           /* 0-50 */
--aqi-moderate: #FFFF00;       /* 51-100 */
--aqi-usg: #FF7E00;            /* 101-150 */
--aqi-unhealthy: #FF0000;      /* 151-200 */
--aqi-very-unhealthy: #8F3F97; /* 201-300 */
--aqi-hazardous: #7E0023;      /* 301+ */

/* Backgrounds */
--bg-primary: #0A0E14;         /* Dashboard background */
--bg-secondary: #1A1F2E;       /* Cards */
--bg-tertiary: #242B3D;        /* Elevated surfaces */

/* Text */
--text-primary: #E8EAED;       /* Primary text */
--text-secondary: #A8AAAD;     /* Labels */
```

### Typography Scale
```css
/* Fonts */
--font-primary: 'Space Grotesk', sans-serif;  /* UI */
--font-mono: 'Roboto Mono', monospace;        /* Data */

/* Sizes */
--text-h1: 32px;        /* Page titles */
--text-h2: 24px;        /* Section headers */
--text-data-hero: 64px; /* AQI value */
--text-data-lg: 32px;   /* Parameter values */
```

### Spacing System
```css
/* 4px base grid */
--space-xs: 4px;
--space-sm: 8px;
--space-md: 12px;
--space-lg: 16px;
--space-xl: 24px;
--space-2xl: 32px;
```

---

## 📝 Version Control

**Current Version:** 1.0
**Last Updated:** February 16, 2026

**Change Log:**
- 1.0 (Feb 16, 2026): Initial design system with 6 wireframe pages

**Future Enhancements:**
- Light theme variant (Phase 2)
- High-contrast mode for accessibility (Phase 2)
- Customizable color schemes per user (Phase 3)
- Advanced micro-interactions library (Phase 3)

---

## 📞 Support & Feedback

For questions or suggestions about this design system, refer to the implementation team or update this documentation with improvements.

---

**End of Design Guidelines Overview**
