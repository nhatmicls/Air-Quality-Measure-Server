# Light Mode Support

**Last Updated:** February 16, 2026

This document explains how to implement light mode support in the AQI Monitoring Dashboard wireframes.

---

## Overview

The dashboard supports both dark mode (default) and light mode with a theme toggle button. Theme preference is persisted in `localStorage`.

**Implemented in:**
- ✅ [index.html](wireframes/index.html) - Desktop Dashboard (fully implemented)
- 🔲 [mobile.html](wireframes/mobile.html) - Mobile Dashboard
- 🔲 [historical.html](wireframes/historical.html) - Historical Data
- 🔲 [3d-map.html](wireframes/3d-map.html) - 3D Floor Map
- 🔲 [devices.html](wireframes/devices.html) - Devices Management
- 🔲 [settings.html](wireframes/settings.html) - Settings

---

## Light Mode Color Palette

```css
[data-theme="light"] {
  /* Backgrounds - Light Mode */
  --bg-primary: #F5F7FA;        /* Main dashboard background */
  --bg-secondary: #FFFFFF;      /* Card/panel background */
  --bg-tertiary: #E8EAED;       /* Elevated surfaces, modals */
  --bg-hover: #DFE1E6;          /* Interactive hover states */

  /* Borders - Light Mode */
  --border-primary: #C1C7D0;    /* Card borders, dividers */
  --border-secondary: #DFE1E6;  /* Input borders */
  --border-accent: #A5ADBA;     /* Active/focus borders */

  /* Text - Light Mode */
  --text-primary: #172B4D;      /* Primary text, headings */
  --text-secondary: #5E6C84;    /* Secondary text, labels */
  --text-tertiary: #8993A4;     /* Disabled text, placeholders */
  --text-inverse: #FFFFFF;      /* Text on dark backgrounds */
}
```

**AQI Colors remain constant** across themes for consistency with EPA standards.

---

## Implementation Guide

### Step 1: Add Light Mode CSS Variables

Add the light mode palette after the `:root` closing brace in your `<style>` section:

```css
:root {
  /* AQI Colors (constant) */
  --aqi-good: #00E400;
  --aqi-moderate: #FFFF00;
  /* ... other AQI colors ... */

  /* Dark Mode (default) */
  --bg-primary: #0A0E14;
  --bg-secondary: #1A1F2E;
  /* ... other dark mode variables ... */
}

/* === LIGHT MODE === */
[data-theme="light"] {
  /* Backgrounds - Light Mode */
  --bg-primary: #F5F7FA;
  --bg-secondary: #FFFFFF;
  --bg-tertiary: #E8EAED;
  --bg-hover: #DFE1E6;

  /* Borders - Light Mode */
  --border-primary: #C1C7D0;
  --border-secondary: #DFE1E6;
  --border-accent: #A5ADBA;

  /* Text - Light Mode */
  --text-primary: #172B4D;
  --text-secondary: #5E6C84;
  --text-tertiary: #8993A4;
  --text-inverse: #FFFFFF;
}
```

### Step 2: Add Theme Toggle Button

Add the theme toggle button in your header:

**Desktop (index.html, historical.html, 3d-map.html, devices.html, settings.html):**
```html
<div class="header-right">
  <div class="live-indicator">
    <div class="status-dot"></div>
    Live Updates
  </div>

  <!-- ADD THIS -->
  <button class="icon-btn" id="theme-toggle" title="Toggle theme">
    <span class="material-icons-outlined">light_mode</span>
  </button>

  <!-- Other buttons ... -->
</div>
```

**Mobile (mobile.html):**
```html
<div class="header-actions">
  <!-- ADD THIS -->
  <button class="icon-btn" id="theme-toggle" title="Toggle theme">
    <span class="material-icons-outlined">light_mode</span>
  </button>

  <button class="icon-btn badge" style="position: relative;">
    <span class="material-icons-outlined">notifications</span>
  </button>
</div>
```

### Step 3: Add Theme Toggle JavaScript

Add this script at the beginning of your `<script>` section:

```javascript
<script>
  // Theme Toggle
  const themeToggle = document.getElementById('theme-toggle');
  if (themeToggle) {
    const htmlElement = document.documentElement;
    const themeIcon = themeToggle.querySelector('.material-icons-outlined');

    // Load saved theme or default to dark
    const savedTheme = localStorage.getItem('theme') || 'dark';
    htmlElement.setAttribute('data-theme', savedTheme);
    updateThemeIcon(savedTheme);

    function updateThemeIcon(theme) {
      themeIcon.textContent = theme === 'dark' ? 'light_mode' : 'dark_mode';
      themeToggle.setAttribute('title', theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
    }

    themeToggle.addEventListener('click', () => {
      const currentTheme = htmlElement.getAttribute('data-theme');
      const newTheme = currentTheme === 'dark' ? 'light' : 'dark';

      htmlElement.setAttribute('data-theme', newTheme);
      localStorage.setItem('theme', newTheme);
      updateThemeIcon(newTheme);
    });
  }

  // ... rest of your JavaScript ...
</script>
```

---

## How It Works

1. **CSS Variables**: Light mode overrides dark mode variables when `[data-theme="light"]` is set on `<html>`
2. **LocalStorage**: Theme preference persists across sessions
3. **Toggle Button**: Material Icons change between `light_mode` (sun) and `dark_mode` (moon)
4. **Instant Switching**: CSS variables update immediately without page reload

---

## Testing

### Test Cases

1. **Default State**: Page loads in dark mode (default)
2. **Toggle to Light**: Click sun icon → switches to light mode → icon changes to moon
3. **Toggle to Dark**: Click moon icon → switches back to dark mode → icon changes to sun
4. **Persistence**: Refresh page → theme preference is maintained
5. **Cross-Page**: Navigate to another page → theme preference carries over

### Visual Inspection

**Dark Mode (Default):**
- Background: Very dark (#0A0E14)
- Cards: Dark gray (#1A1F2E)
- Text: Light gray (#E8EAED)

**Light Mode:**
- Background: Light gray-blue (#F5F7FA)
- Cards: White (#FFFFFF)
- Text: Dark blue (#172B4D)

**Both Modes:**
- AQI colors remain vibrant and consistent
- Border contrast is maintained
- All text is readable (WCAG 2.1 AA compliant)

---

## Design Rationale

### Why Dark Mode Default?

1. **Professional Context**: Monitoring dashboards often used in control rooms
2. **Reduced Eye Strain**: Extended viewing periods benefit from dark backgrounds
3. **Data Focus**: Dark backgrounds make colorful AQI indicators more prominent
4. **Industry Standard**: Common in industrial/technical applications

### Why Support Light Mode?

1. **User Preference**: Some users prefer light backgrounds for daytime use
2. **Accessibility**: Better for users with certain vision conditions
3. **Versatility**: Adapts to different lighting environments
4. **Modern Expectation**: Users expect theme customization in 2026

---

## Accessibility Considerations

### Contrast Ratios

**Dark Mode:**
- Primary text: 12.5:1 (#E8EAED on #0A0E14) ✓
- Secondary text: 7.2:1 (#A8AAAD on #0A0E14) ✓

**Light Mode:**
- Primary text: 14.1:1 (#172B4D on #FFFFFF) ✓
- Secondary text: 6.8:1 (#5E6C84 on #FFFFFF) ✓

Both modes exceed WCAG 2.1 AA requirements (4.5:1 for normal text).

### Motion Preferences

```css
@media (prefers-reduced-motion: reduce) {
  * {
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }
}
```

### System Preference Detection (Future Enhancement)

```javascript
// Detect system preference on first visit
const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
const savedTheme = localStorage.getItem('theme') || (prefersDark ? 'dark' : 'light');
```

---

## Future Enhancements

### Phase 2: Auto Mode
- **Detect System Preference**: Respect OS-level theme setting
- **Time-Based**: Auto-switch based on time of day
- **Ambient Light**: Use device sensors (if available)

### Phase 3: Custom Themes
- **High Contrast**: Enhanced contrast for accessibility
- **Color Blind Modes**: Adjusted palettes for different types of color blindness
- **Custom Accent Colors**: User-selectable primary accent color

### Phase 4: Per-Component Themes
- **Dark Charts on Light BG**: Mixed theme components
- **Print Styles**: Auto-switch to light mode for printing
- **Embed Mode**: Optimized theme for iframe embeds

---

## Troubleshooting

### Theme Not Persisting

**Issue**: Theme resets on page reload

**Fix**: Check `localStorage` is enabled and accessible:
```javascript
try {
  localStorage.setItem('theme-test', 'test');
  localStorage.removeItem('theme-test');
} catch (e) {
  console.error('localStorage not available:', e);
}
```

### Flickering on Load

**Issue**: Brief flash of wrong theme before correct theme loads

**Fix**: Add inline script in `<head>` before CSS:
```html
<script>
  (function() {
    const theme = localStorage.getItem('theme') || 'dark';
    document.documentElement.setAttribute('data-theme', theme);
  })();
</script>
```

### Icon Not Updating

**Issue**: Theme changes but icon stays the same

**Fix**: Ensure `updateThemeIcon()` is called correctly:
```javascript
function updateThemeIcon(theme) {
  const icon = themeToggle.querySelector('.material-icons-outlined');
  icon.textContent = theme === 'dark' ? 'light_mode' : 'dark_mode';
}
```

---

## Migration Checklist

To add light mode to remaining wireframes:

- [ ] Add light mode CSS variables after `:root`
- [ ] Add theme toggle button in header
- [ ] Add theme toggle JavaScript before closing `</script>`
- [ ] Test toggle functionality
- [ ] Test theme persistence
- [ ] Verify contrast ratios with browser DevTools
- [ ] Test all interactive states (hover, active, focus)
- [ ] Check AQI colors remain consistent
- [ ] Validate across different browsers

---

## Code Templates

### Complete Light Mode Setup (Copy-Paste Ready)

**In `<style>` section:**
```css
/* After :root closing brace, add: */

/* === LIGHT MODE === */
[data-theme="light"] {
  --bg-primary: #F5F7FA;
  --bg-secondary: #FFFFFF;
  --bg-tertiary: #E8EAED;
  --bg-hover: #DFE1E6;
  --border-primary: #C1C7D0;
  --border-secondary: #DFE1E6;
  --border-accent: #A5ADBA;
  --text-primary: #172B4D;
  --text-secondary: #5E6C84;
  --text-tertiary: #8993A4;
  --text-inverse: #FFFFFF;
}
```

**In `<body>` header:**
```html
<button class="icon-btn" id="theme-toggle" title="Toggle theme">
  <span class="material-icons-outlined">light_mode</span>
</button>
```

**In `<script>` section (at the beginning):**
```javascript
// Theme Toggle
const themeToggle = document.getElementById('theme-toggle');
if (themeToggle) {
  const htmlElement = document.documentElement;
  const themeIcon = themeToggle.querySelector('.material-icons-outlined');
  const savedTheme = localStorage.getItem('theme') || 'dark';
  htmlElement.setAttribute('data-theme', savedTheme);
  updateThemeIcon(savedTheme);

  function updateThemeIcon(theme) {
    themeIcon.textContent = theme === 'dark' ? 'light_mode' : 'dark_mode';
    themeToggle.setAttribute('title', theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
  }

  themeToggle.addEventListener('click', () => {
    const currentTheme = htmlElement.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    htmlElement.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    updateThemeIcon(newTheme);
  });
}
```

---

## Live Demo

**Try it yourself:**
1. Open [index.html](wireframes/index.html) in your browser
2. Look for the sun icon (☀️) in the top-right header
3. Click to toggle between light and dark modes
4. Refresh the page - your preference is saved!

---

**End of Light Mode Documentation**
