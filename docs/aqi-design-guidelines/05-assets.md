# Logo & Visual Assets

**Last Updated:** February 16, 2026

This document references the detailed logo and visual asset specifications for the AQI Monitoring Dashboard.

---

## Overview

All logo and visual asset specifications are documented in:

**📄 [Logo & Asset Descriptions](../logo-asset-descriptions.md)**

This file contains:
- Primary logo design concept (hexagonal mark)
- Typography lockup specifications
- Logo variations (icon, horizontal, monochrome)
- Supporting visual assets (empty states, illustrations)
- Custom icon set specifications
- 3D asset specifications for floor map
- Gauge chart visual design
- Image generation prompts for AI tools
- Asset delivery formats

---

## Quick Reference

### Primary Logo

**Concept:** "AirMonitor" Logo
- **Style:** Geometric, Angular, Technical
- **Primary Mark:** Hexagonal outer frame with 3 horizontal bars
- **Colors:** Gradient from cyan (#00BCD4) to green (#00E400)
- **Dimensions:** 512x512px square format, scalable vector

### Color Treatment

```css
Hexagon outline: #00BCD4 (accent-primary)
Bottom bar: #00E400 (aqi-good)
Middle bar: Linear gradient #00E400 → #00BCD4
Top bar: #00BCD4 (accent-primary)
```

### Typography Lockup

- **Wordmark:** "AirMonitor" in Space Grotesk Bold 48px
- **Positioned:** Below hexagon mark, centered
- **Color:** #E8EAED (text-primary)
- **Letter-spacing:** -0.5px

---

## Logo Variations

### Mark Only (Icon)
- Hexagon + bars without wordmark
- Use for: Favicon, mobile app icon, small UI elements
- Minimum size: 32x32px

### Horizontal Lockup
- Mark on left, wordmark on right, aligned center
- Use for: Header navigation, email signatures
- Aspect ratio: ~3:1

### Monochrome Version
- Single color: #E8EAED on dark backgrounds
- Single color: #0A0E14 on light backgrounds (future use)
- Use for: Print, low-color contexts

---

## Icon System

**Icon Library:** Material Icons (Outlined variant)

### Custom Air Quality Status Icons (24x24px)
- **Good:** Checkmark inside circle (green #00E400)
- **Moderate:** Exclamation inside triangle (yellow #FFFF00)
- **Unhealthy:** Cross inside octagon (red #FF0000)
- **Hazardous:** Skull silhouette inside hexagon (maroon #7E0023)
- **Design:** Sharp angles, 2px stroke weight, outline style

### Custom Parameter Icons (24x24px)
- **CO2:** Molecule diagram (3 circles connected)
- **PM2.5/PM10:** Particle cluster (irregular polygon)
- **Temperature:** Thermometer (rectangular body)
- **Humidity:** Water droplet (angular geometric droplet)
- **Oxygen:** O2 text in rectangular badge
- **VOC:** Flask/beaker outline

---

## Empty State Illustrations

### No Devices Connected
- Isometric building outline (rectangular, angular)
- Floating sensor icons (disconnected/faded)
- Color: Monochromatic grayscale with cyan accent (#00BCD4)
- Style: Line art, 2px stroke weight
- Dimensions: 600x400px

### No Historical Data
- Flat illustration of empty line chart grid
- Placeholder data points as hollow circles
- Color: Dark gray (#3D4556) on dark background
- Style: Minimalist, technical blueprint aesthetic
- Dimensions: 800x400px

### Error State - Sensor Offline
- Icon: Hexagonal sensor device with disconnected wifi symbol
- Red accent (#FF0000)
- Dimensions: 200x200px
- Style: Solid geometric shapes, isometric view

---

## 3D Assets for Floor Map

### 3D Building Model
- **Style:** Low-poly isometric, angular geometric
- **Camera Angle:** 30° pitch, 45° yaw (isometric view)
- **Materials:**
  - Walls: Matte gray (#242B3D) with subtle edge highlights
  - Floors: Darker gray (#1A1F2E) with grid pattern overlay
  - Windows: Transparent cyan tint (#00BCD4 at 0.2 opacity)

### Sensor Markers (3D)
- **Geometry:** Small hexagonal prisms (10px diameter, 5px height)
- **Color:** Dynamic based on AQI reading (EPA colors)
- **Animation:** Gentle pulsing glow (opacity 0.6 → 1.0, 2s loop)
- **Interaction:** Scale up 1.2x on hover

### Room Highlighting
- **Hover state:** Semi-transparent floor fill matching AQI status
- **Border:** 2px outline in matching AQI color
- **Transition:** 150ms ease-out

---

## Background Patterns

### Dashboard Subtle Pattern
- Repeating hexagonal grid outline (faint)
- Color: #1A1F2E with 0.3 opacity
- Size: 40px hexagons, 80px repeat
- Use for: Dashboard background texture (subtle depth)

### Data Visualization Grid
- Rectangular grid lines for chart backgrounds
- Color: #3D4556, 1px stroke
- Spacing: 50px horizontal, 25px vertical
- Style: Blueprint/technical drawing aesthetic

---

## Gauge Chart Visual Design

### Hero AQI Gauge (Vertical Column)

**Design Specifications:**
- Width: 100%
- Height: 280px (desktop), 200px (mobile)
- Border: 2px solid var(--border-primary)
- Background: var(--bg-tertiary)
- Fill: Color-coded based on AQI value
- Transition: 800ms ease-out

**Center Value Display:**
- Font: Roboto Mono Bold 64px
- Color: Dynamic (matches current AQI segment color)
- Shadow: 0 2px 8px rgba(0, 0, 0, 0.5)
- Below value: Category label (e.g., "Good") in Space Grotesk 16px

---

## Asset Delivery Formats

### Logo
- **SVG:** Vector, scalable (primary format)
- **PNG:** 512x512px, 1024x1024px for high-DPI
- **Favicon:** ICO format (16x16, 32x32, 48x48 embedded)

### Illustrations
- **SVG:** Preferred for scalability
- **PNG:** Fallback with alpha channel
- **WebP:** Optimized web delivery

### Icons
- **Icon font:** Future enhancement
- **Individual SVG files:** For flexibility
- **Sprite sheet:** For performance

### 3D Models
- **Format:** glTF (.gltf + .bin) for Three.js compatibility
- **Optimization:** <10k polygons per building
- **Lighting:** Baked lighting for performance

---

## Image Generation with AI

For detailed AI image generation prompts (logo, empty states, 3D models), refer to the **Image Generation Prompts** section in:

**📄 [Logo & Asset Descriptions](../logo-asset-descriptions.md)**

---

## Color Management

**Color Space:** sRGB for web
**Hex Codes:** Always use exact values from design guidelines
**Accessibility:** Ensure 4.5:1 contrast ratio for all text overlays on illustrations

---

## Logo Usage Rules

### Do:
- Use official logo files, never recreate from scratch
- Maintain aspect ratio when resizing
- Use appropriate logo variation for context (mark only, horizontal, monochrome)
- Ensure clear space around logo

### Don't:
- Distort, rotate, or skew logo
- Change colors outside approved palette
- Add effects (drop shadows, glows, gradients on logo itself)
- Place on low-contrast backgrounds

---

## Accessibility Considerations

- All icons must have text labels or ARIA descriptions
- Illustrations should not convey critical information through color alone
- Provide alt text for all decorative and informative images
- Ensure SVG titles and descriptions for screen readers

---

## Asset File Structure

```
docs/
├── assets/
│   ├── logo/
│   │   ├── logo.svg
│   │   ├── logo-icon.svg
│   │   ├── logo-horizontal.svg
│   │   ├── logo-monochrome.svg
│   │   ├── logo-512.png
│   │   └── favicon.ico
│   ├── illustrations/
│   │   ├── empty-state-no-devices.svg
│   │   ├── empty-state-no-data.svg
│   │   └── error-sensor-offline.svg
│   ├── icons/
│   │   ├── aqi-good.svg
│   │   ├── aqi-moderate.svg
│   │   ├── aqi-unhealthy.svg
│   │   ├── aqi-hazardous.svg
│   │   ├── param-co2.svg
│   │   ├── param-pm25.svg
│   │   └── ...
│   └── 3d-models/
│       ├── building-floor1.gltf
│       ├── building-floor2.gltf
│       └── ...
```

---

## Next Steps

1. **Generate logo** using AI multimodal tools (reference prompts in asset descriptions)
2. **Create empty state illustrations** following specifications
3. **Design custom parameter icons** in Figma or Illustrator
4. **Model 3D building** in Blender and export to glTF
5. **Optimize all assets** for web delivery (compression, formats)

---

**For complete asset specifications, refer to:**
**📄 [Logo & Asset Descriptions](../logo-asset-descriptions.md)**

---

**End of Assets Reference**
