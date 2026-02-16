# Component Specifications

**Last Updated:** February 16, 2026

This document provides detailed specifications for all UI components used in the AQI Monitoring Dashboard.

---

## Buttons

### Primary Button (CTA)

```css
.btn-primary {
  background: var(--accent-primary);
  color: var(--text-inverse);
  padding: 12px 24px;
  font: 14px 'Space Grotesk', sans-serif;
  font-weight: 500;
  border: none;
  border-radius: 0; /* NO ROUNDING */
  cursor: pointer;
  transition: background 150ms ease-out;
  min-height: 44px; /* Touch target */
}

/* Hover */
.btn-primary:hover {
  background: #00A8C0; /* Darker cyan */
}

/* Active */
.btn-primary:active {
  background: #008FA8;
}

/* Disabled */
.btn-primary:disabled {
  background: var(--bg-tertiary);
  color: var(--text-tertiary);
  cursor: not-allowed;
}
```

### Secondary Button (Outline)

```css
.btn-secondary {
  background: transparent;
  color: var(--text-primary);
  padding: 12px 24px;
  border: 2px solid var(--border-accent);
  border-radius: 0;
  font: 14px 'Space Grotesk', sans-serif;
  font-weight: 500;
  cursor: pointer;
  transition: background 150ms ease-out, border-color 150ms ease-out;
  min-height: 44px;
}

/* Hover */
.btn-secondary:hover {
  background: var(--bg-hover);
  border-color: var(--accent-primary);
}
```

### Icon Button

```css
.btn-icon {
  width: 40px;
  height: 40px;
  background: transparent;
  border: none;
  color: var(--text-secondary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 150ms ease-out, color 150ms ease-out;
}

/* Hover */
.btn-icon:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}
```

---

## Cards

### Standard Card

```css
.card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-primary);
  border-radius: 0; /* Sharp edges */
  padding: 24px;
  box-shadow: none; /* Flat design */
  transition: border-color 150ms ease-out, background 150ms ease-out;
}

/* Hover (Interactive Cards) */
.card:hover {
  border-color: var(--border-accent);
  background: var(--bg-tertiary);
}
```

### Alert Card

```css
.card-alert {
  background: var(--bg-secondary);
  border: 1px solid var(--border-primary);
  border-left: 4px solid var(--aqi-unhealthy);
  border-radius: 0;
  padding: 24px;
  background: rgba(255, 0, 0, 0.05); /* Subtle red tint */
}
```

### Status Card with AQI Color

```css
.card-status {
  background: var(--bg-secondary);
  border: 1px solid var(--border-primary);
  border-top: 4px solid var(--aqi-good); /* Dynamic based on status */
  border-radius: 0;
  padding: 16px;
}

.card-status .value {
  font: 32px 'Roboto Mono', monospace;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.card-status .label {
  font: 12px 'Space Grotesk', sans-serif;
  font-weight: 500;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.card-status .unit {
  font: 14px 'Roboto Mono', monospace;
  color: var(--text-secondary);
}
```

---

## Forms

### Text Input

```css
.input-text {
  background: var(--bg-tertiary);
  border: 2px solid var(--border-secondary);
  border-radius: 0;
  padding: 12px 16px;
  color: var(--text-primary);
  font: 14px 'Space Grotesk', sans-serif;
  width: 100%;
  transition: border-color 150ms ease-out;
}

/* Focus */
.input-text:focus {
  border-color: var(--accent-primary);
  outline: none;
}

/* Error */
.input-text.error {
  border-color: var(--accent-error);
}

/* Placeholder */
.input-text::placeholder {
  color: var(--text-tertiary);
}
```

### Dropdown/Select

```css
.input-select {
  background: var(--bg-tertiary);
  border: 2px solid var(--border-secondary);
  border-radius: 0;
  padding: 12px 40px 12px 16px;
  color: var(--text-primary);
  font: 14px 'Space Grotesk', sans-serif;
  width: 100%;
  cursor: pointer;
  appearance: none;
  background-image: url('data:image/svg+xml;utf8,<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="%23E8EAED"><path d="M8 11L3 6h10z"/></svg>');
  background-position: right 12px center;
  background-repeat: no-repeat;
  transition: border-color 150ms ease-out;
}

/* Focus */
.input-select:focus {
  border-color: var(--accent-primary);
  outline: none;
}
```

### Toggle Switch

```css
.toggle {
  position: relative;
  display: inline-block;
  width: 48px;
  height: 24px;
}

.toggle input {
  opacity: 0;
  width: 0;
  height: 0;
}

.toggle-slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: var(--bg-tertiary);
  transition: 150ms;
  border: 2px solid var(--border-secondary);
}

.toggle-slider:before {
  position: absolute;
  content: "";
  height: 16px;
  width: 16px;
  left: 2px;
  bottom: 2px;
  background-color: var(--text-secondary);
  transition: 150ms;
}

input:checked + .toggle-slider {
  background-color: var(--accent-primary);
  border-color: var(--accent-primary);
}

input:checked + .toggle-slider:before {
  transform: translateX(24px);
  background-color: white;
}
```

---

## Tables

### Data Table

```css
.data-table {
  width: 100%;
  border-collapse: collapse;
}

/* Header */
.data-table th {
  background: var(--bg-tertiary);
  color: var(--text-secondary);
  font: 12px 'Space Grotesk', sans-serif;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  text-align: left;
  padding: 12px 16px;
  border-bottom: 2px solid var(--border-primary);
}

/* Rows */
.data-table td {
  padding: 16px;
  border-bottom: 1px solid var(--border-primary);
  font: 14px 'Roboto Mono', monospace; /* Data values */
  color: var(--text-primary);
}

/* Hover Row */
.data-table tr:hover {
  background: var(--bg-hover);
}

/* Sortable Column */
.data-table th.sortable {
  cursor: pointer;
  position: relative;
}

.data-table th.sortable:after {
  content: '↕';
  position: absolute;
  right: 8px;
  color: var(--text-tertiary);
}

.data-table th.sortable.asc:after {
  content: '↑';
  color: var(--accent-primary);
}

.data-table th.sortable.desc:after {
  content: '↓';
  color: var(--accent-primary);
}
```

---

## Gauges

### Vertical AQI Gauge

**Design Specifications:**
```
Width: 100%
Height: 280px (desktop), 200px (mobile)
Border: 2px solid var(--border-primary)
Background: var(--bg-tertiary)
Fill: Color-coded based on AQI value
Transition: 800ms ease-out
```

**HTML Structure:**
```html
<div class="gauge-column">
  <div class="gauge-column-fill" style="height: 9.4%; background-color: var(--aqi-good);"></div>
  <div class="gauge-value">47</div>
  <div class="gauge-category">GOOD</div>
</div>
```

**CSS:**
```css
.gauge-column {
  width: 100%;
  height: 280px;
  border: 2px solid var(--border-primary);
  background: var(--bg-tertiary);
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  overflow: hidden;
}

.gauge-column-fill {
  position: absolute;
  bottom: 0;
  left: 0;
  width: 100%;
  height: 9.4%; /* Dynamic: (AQI value / 500) * 100% */
  background-color: var(--aqi-good); /* Dynamic based on AQI */
  transition: height 0.8s ease-out, background-color 0.8s ease-out;
}

.gauge-value {
  font: 64px 'Roboto Mono', monospace;
  font-weight: 700;
  color: var(--text-primary);
  z-index: 2;
  margin-bottom: 8px;
}

.gauge-category {
  font: 16px 'Space Grotesk', sans-serif;
  font-weight: 500;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 1px;
  z-index: 2;
}
```

**AQI to Color Mapping:**
```javascript
function getAqiColor(aqi) {
  if (aqi <= 50) return '#00E400';      // Good
  if (aqi <= 100) return '#FFFF00';     // Moderate
  if (aqi <= 150) return '#FF7E00';     // USG
  if (aqi <= 200) return '#FF0000';     // Unhealthy
  if (aqi <= 300) return '#8F3F97';     // Very Unhealthy
  return '#7E0023';                     // Hazardous
}

function getAqiCategory(aqi) {
  if (aqi <= 50) return 'GOOD';
  if (aqi <= 100) return 'MODERATE';
  if (aqi <= 150) return 'UNHEALTHY FOR SENSITIVE GROUPS';
  if (aqi <= 200) return 'UNHEALTHY';
  if (aqi <= 300) return 'VERY UNHEALTHY';
  return 'HAZARDOUS';
}
```

### Parameter Cards (4x4 Grid)

**Design Specifications:**
```
Min-height: 110px
Border-top: 4px solid (dynamic AQI color)
Padding: 16px
Grid: 4 columns on desktop
```

**HTML Structure:**
```html
<div class="param-card" style="border-top-color: var(--aqi-good);">
  <div class="param-label">CO₂</div>
  <div class="param-value">580</div>
  <div class="param-unit">ppm</div>
</div>
```

**CSS:**
```css
.param-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-primary);
  border-top: 4px solid transparent; /* Dynamic */
  border-radius: 0;
  padding: 16px;
  min-height: 110px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.param-label {
  font: 12px 'Space Grotesk', sans-serif;
  font-weight: 500;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 12px;
}

.param-value {
  font: 32px 'Roboto Mono', monospace;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.param-unit {
  font: 14px 'Roboto Mono', monospace;
  color: var(--text-secondary);
}
```

---

## Navigation

### Desktop Sidebar

```css
.sidebar {
  width: 240px;
  height: 100vh;
  background: var(--bg-secondary);
  border-right: 1px solid var(--border-primary);
  padding: 24px 0;
  position: fixed;
  left: 0;
  top: 0;
}

.sidebar-nav-item {
  display: flex;
  align-items: center;
  padding: 12px 24px;
  color: var(--text-secondary);
  font: 14px 'Space Grotesk', sans-serif;
  font-weight: 500;
  cursor: pointer;
  transition: background 150ms ease-out, color 150ms ease-out;
}

.sidebar-nav-item:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.sidebar-nav-item.active {
  background: var(--bg-tertiary);
  color: var(--accent-primary);
  border-left: 4px solid var(--accent-primary);
}

.sidebar-nav-item .icon {
  width: 24px;
  height: 24px;
  margin-right: 12px;
}
```

### Mobile Bottom Navigation

```css
.bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: 64px;
  background: var(--bg-secondary);
  border-top: 1px solid var(--border-primary);
  display: flex;
  justify-content: space-around;
  align-items: center;
  z-index: 100;
}

.bottom-nav-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
  color: var(--text-secondary);
  font: 11px 'Space Grotesk', sans-serif;
  font-weight: 500;
  cursor: pointer;
  padding: 8px 16px;
  transition: color 150ms ease-out;
  min-width: 72px;
}

.bottom-nav-item:hover {
  color: var(--text-primary);
}

.bottom-nav-item.active {
  color: var(--accent-primary);
}

.bottom-nav-item .icon {
  width: 24px;
  height: 24px;
}
```

---

## Modal/Dialog

```css
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  animation: fadeIn 250ms ease-out;
}

.modal {
  background: var(--bg-tertiary);
  border: 1px solid var(--border-primary);
  border-radius: 0;
  padding: 32px;
  max-width: 600px;
  width: 90%;
  max-height: 80vh;
  overflow-y: auto;
  animation: slideUp 250ms ease-out;
}

.modal-header {
  font: 24px 'Space Grotesk', sans-serif;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 16px;
}

.modal-body {
  font: 14px 'Space Grotesk', sans-serif;
  color: var(--text-secondary);
  line-height: 1.6;
  margin-bottom: 24px;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
```

---

## Loading States

### Skeleton Loader

```css
.skeleton {
  background: linear-gradient(
    90deg,
    var(--bg-secondary) 25%,
    var(--bg-tertiary) 50%,
    var(--bg-secondary) 75%
  );
  background-size: 200% 100%;
  animation: loading 1.5s ease-in-out infinite;
  border-radius: 0;
}

@keyframes loading {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}

.skeleton-text {
  height: 14px;
  margin-bottom: 8px;
}

.skeleton-card {
  height: 120px;
}
```

### Spinner

```css
.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid var(--bg-tertiary);
  border-top-color: var(--accent-primary);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
```

---

**End of Component Specifications**
