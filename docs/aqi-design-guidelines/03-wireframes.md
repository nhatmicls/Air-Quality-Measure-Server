# Wireframes & Page Layouts

**Last Updated:** February 16, 2026

This document provides detailed specifications for all 6 wireframe pages in the AQI Monitoring Dashboard.

---

## Wireframe Files

All wireframes are located in `wireframes/`:

1. **Desktop Dashboard** - `index.html`
2. **Mobile Dashboard** - `mobile.html`
3. **Historical Data** - `historical.html`
4. **3D Floor Map** - `3d-map.html`
5. **Devices Management** - `devices.html`
6. **Settings** - `settings.html`

**To view:** Open HTML files directly in a web browser (1920x1080 recommended for desktop pages, 375x667 for mobile).

---

## 1. Desktop Dashboard (`index.html`)

**Purpose:** Main monitoring view showing real-time AQI and all 14 air quality parameters.

**Viewport:** 1920x1080px (Desktop)

### Layout Structure

#### Top Header
- Logo/Brand: "AQI Monitor" (left)
- Navigation: Dashboard, Historical, 3D Map, Devices, Settings
- User profile and notifications (right)
- Height: 64px
- Background: var(--bg-secondary)

#### Building Overview (Full Width)
- 4 statistics cards in horizontal row:
  1. **Active Sensors**: 24 sensors (green indicator)
  2. **Overall AQI**: 47 Good (color-coded)
  3. **Alerts**: 0 Active (yellow/red indicator)
  4. **Last Update**: 2 seconds ago (timestamp)
- Card height: ~100px
- Grid: 4 equal columns
- Border-top: 4px solid (dynamic color)

#### Main Content (2-Column Layout)

**Left Column (4 cols)**: AQI Gauge
- Vertical fill column gauge (280px height)
- Current AQI: 47 (hero value, 64px Roboto Mono)
- Category: "GOOD" (16px Space Grotesk)
- Fill percentage: 9.4% (47/500 * 100%)
- Fill color: #00E400 (green)
- Background: var(--bg-tertiary)
- Border: 2px solid var(--border-primary)
- Smooth transition: 800ms ease-out

**Right Column (8 cols)**: Parameter Cards Grid
- 4x4 grid layout (14 parameters + 2 empty slots)
- Parameters:
  - Row 1: CO₂ (580 ppm), PM2.5 (12 µg/m³), PM10 (25 µg/m³), Temp (24°C)
  - Row 2: Humid (55%), CO (0.5 ppm), H₂S (0.002 ppm), NH₃ (0.1 ppm)
  - Row 3: CH₄ (1.8 ppm), C₃H₈ (0.01 ppm), O₂ (20.9%), O₃ (0.03 ppm)
  - Row 4: SO₂ (0.005 ppm), [empty], [empty], [empty]
- Card specs:
  - Min-height: 110px
  - Padding: 16px
  - Border-top: 4px solid (dynamic AQI color)
  - Value: 32px Roboto Mono
  - Label: 12px Space Grotesk uppercase
  - Unit: 14px Roboto Mono

### Interactive Features

**Real-time Updates:**
- AQI gauge animates to new values (800ms transition)
- Parameter cards update every 2 seconds via WebSocket
- "Last Update" timestamp refreshes continuously
- Color-coded borders change dynamically based on thresholds

**Demo Animation:**
- Cycles through AQI values: 25 → 75 → 125 → 175 → 250 → 400
- Categories: Good → Moderate → USG → Unhealthy → Very Unhealthy → Hazardous
- Colors update automatically
- 3-second intervals between changes

### Responsive Behavior

- **1920px+**: Full layout as described
- **1440-1919px**: Gauge 3 cols, params 9 cols
- **1024-1439px**: Stack vertically, params 3x5 grid
- **768-1023px**: Switch to mobile layout

---

## 2. Mobile Dashboard (`mobile.html`)

**Purpose:** Mobile-optimized dashboard for on-the-go monitoring.

**Viewport:** 375x667px (Mobile)

### Layout Structure

#### Top Bar
- Hamburger menu icon (left)
- Logo: "AQI Monitor" (center)
- Notification icon (right)
- Height: 56px
- Background: var(--bg-secondary)

#### Building Overview (Collapsible)
- Single scrollable row with 4 stat cards:
  1. Active Sensors: 24
  2. Overall AQI: 47 Good
  3. Alerts: 0 Active
  4. Last Update: 2s ago
- Horizontal scroll (snap to cards)
- Card width: 160px
- Gap: 12px

#### AQI Gauge (Full Width)
- Vertical column gauge (200px height)
- Same design as desktop but smaller
- Full-width container
- Margin: 16px

#### Parameter Cards (2-Column Grid)
- 2x7 grid layout (14 parameters)
- Optimized for thumb reach
- Card specs:
  - Min-height: 100px
  - Padding: 12px
  - Smaller typography (28px values)
  - Grid gap: 12px

#### Bottom Navigation
- Fixed bottom bar (64px height)
- 4 tabs:
  1. Dashboard (active)
  2. Historical
  3. 3D Map
  4. Settings
- Icon + label layout
- Active state: accent-primary color

### Navigation Drawer (Hamburger Menu)

- Full-screen overlay
- Background: var(--bg-secondary)
- Slide-in from left (250ms)
- Menu items:
  - Dashboard
  - Historical Data
  - 3D Floor Map
  - Devices
  - Settings
  - Profile
  - Logout

### Mobile-Specific Features

- **Touch Optimized**: 44x44px minimum touch targets
- **Swipe Gestures**: Swipe stat cards horizontally
- **Pull to Refresh**: Refresh data with pull-down gesture
- **Tap to Expand**: Tap parameter card for detailed view
- **Bottom Sheet**: Device details slide up from bottom

---

## 3. Historical Data (`historical.html`)

**Purpose:** Analyze historical trends and export data reports.

**Viewport:** 1920x1080px (Desktop)

### Layout Structure

#### Time Period Selector (Top)
- 6 preset buttons: 24h, 1w, 1m, 3m, 1y, Custom
- Active state: accent-primary background
- Custom: Date range picker modal
- Height: 56px

#### Statistics Cards (Row)
- 4 metric cards:
  1. **Avg AQI**: 52 (Moderate)
  2. **Peak AQI**: 148 (USG)
  3. **Good Days**: 24 / 30 (80%)
  4. **Trend**: ↓ 8% vs last period
- Grid: 4 equal columns
- Icons: trend arrows, colored indicators

#### Multi-Metric Line Chart (Large)
- Chart area: 1600x400px
- X-axis: Time (hourly/daily based on period)
- Y-axis: AQI value (0-500)
- Multiple series (toggleable):
  - AQI (primary line)
  - CO₂ (secondary axis)
  - PM2.5 (secondary axis)
  - Temperature (secondary axis)
- Legend: Top-right with checkboxes
- Zoom: Mouse wheel or range selector
- Tooltip: Hover for exact values
- Library: Recharts or ECharts

#### Heatmap Calendar (Bottom Left)
- Monthly calendar grid
- Each day: color-coded by AQI
- Size: 600x300px
- Tooltip: Date, AQI, category
- Highlight: Today with border

#### Parameter Comparison Table (Bottom Right)
- 14 parameters x 3 columns (Min, Max, Avg)
- Sortable columns
- Scroll: Vertical if >10 rows
- Size: 700x300px

#### Export Options (Top Right)
- Buttons: CSV, PDF, Print
- Icon buttons with labels
- Download directly or print preview

### Interactive Features

- **Time Range Selection**: Click preset or custom range
- **Chart Toggle**: Show/hide metrics on chart
- **Calendar Click**: Jump to specific date
- **Table Sort**: Click column headers
- **Export**: Download data in various formats

---

## 4. 3D Floor Map (`3d-map.html`)

**Purpose:** Visualize sensor locations in 3D building model with spatial context.

**Viewport:** 1920x1080px (Desktop)

### Layout Structure

#### Floor Selector Panel (Left Sidebar)
- Vertical list of floors:
  - All Floors
  - Floor 5
  - Floor 4
  - Floor 3
  - Floor 2
  - Floor 1 (active)
- Active state: accent-primary background
- Width: 200px

#### 3D Viewport (Center)
- Canvas area: 1200x800px
- Placeholder: CSS transform isometric view
- Camera controls (top-right):
  - Zoom In / Out
  - Reset View
  - 2D / 3D Toggle
  - Show/Hide Labels
- Library: Three.js (future implementation)

**Sensor Markers:**
- Hexagonal prisms (10px diameter)
- Color: EPA AQI colors
- Animation: Pulsing glow (0.6 → 1.0 opacity, 2s loop)
- Hover: Scale 1.2x, show tooltip
- Click: Load details in sidebar

**Room Highlighting:**
- Hover: Semi-transparent floor fill
- Border: 2px outline matching AQI color
- Transition: 150ms ease-out

#### Legend Panel (Bottom Left)
- AQI Scale: 6 color swatches
  - Good (0-50)
  - Moderate (51-100)
  - USG (101-150)
  - Unhealthy (151-200)
  - Very Unhealthy (201-300)
  - Hazardous (301+)
- Sensor Status:
  - Online (green dot)
  - Offline (gray dot)
  - Low Battery (yellow dot)

#### Sensor Details Panel (Right Sidebar)
- Triggered by: Click sensor marker
- Width: 320px
- Content:
  - Sensor ID: SN-F1-001
  - Location: Floor 1, Room 101
  - Status: Online
  - Last Update: 2 seconds ago
  - All 14 parameters (compact cards)
  - Battery: 85%
  - Signal: Strong (4 bars)
- Actions:
  - View History
  - Configure
  - Restart

#### Room List Table (Bottom Panel)
- Collapsible panel (toggle button)
- Table columns:
  - Room Number
  - Floor
  - Sensors
  - Avg AQI
  - Status
- Height: 200px (collapsed), 400px (expanded)
- Sortable, filterable

### Interactive Features

- **Floor Navigation**: Click floor button to switch
- **3D Controls**: Rotate, zoom, pan camera
- **Sensor Click**: Load details in sidebar
- **Room Hover**: Highlight room boundaries
- **Legend Toggle**: Show/hide specific AQI ranges
- **Table Expand**: Toggle bottom panel

### Future Enhancement (Three.js)

- Low-poly 3D building model
- Isometric view (30° pitch, 45° yaw)
- Real-time sensor data overlay
- Room-level AQI color fill
- Smooth camera transitions
- Export 3D view as image

---

## 5. Devices Management (`devices.html`)

**Purpose:** Monitor, configure, and manage all IoT sensors and devices.

**Viewport:** 1920x1080px (Desktop)

### Layout Structure

#### Statistics Cards (Top Row)
- 4 cards:
  1. **Total Devices**: 24 sensors
  2. **Online**: 22 sensors (green)
  3. **Offline**: 1 sensor (red)
  4. **Low Battery**: 1 sensor (yellow)
- Grid: 4 equal columns
- Icons: device status indicators

#### Filter Panel (Top Right)
- Search box: "Search by name, ID, room..."
- Dropdowns:
  - Floor: All, F1, F2, F3, F4, F5
  - Status: All, Online, Offline, Low Battery
  - Room Type: All, Office, Meeting Room, Lobby
- Reset Filters button
- Width: 600px

#### Device Table (Main Content)
- Columns:
  1. Device ID (sortable)
  2. Name (sortable)
  3. Location (Floor + Room)
  4. Status (Online/Offline badge)
  5. AQI (color-coded)
  6. Battery (% with icon)
  7. Last Update (timestamp)
  8. Actions (3-dot menu)
- Row height: 60px
- Sortable: Click column headers
- Selectable: Checkboxes for bulk actions
- Pagination: 10 / 25 / 50 per page
- Total: 24 devices

**Actions Menu (3-dot):**
- View Details
- View History
- Configure
- Restart Device
- Remove

#### Bulk Actions (Top Left)
- Visible when: 1+ devices selected
- Buttons:
  - Export Selected (CSV)
  - Restart Selected
  - Configure Group
- Count: "3 selected"

#### Device Details Panel (Slide-in Right)
- Triggered by: Click device row or "View Details"
- Width: 400px
- Slide animation: 250ms from right
- Content:
  - Device Info (ID, Name, Model)
  - Location (Floor, Room)
  - Status & Health
  - All 14 parameters (small cards)
  - Battery & Signal
  - Uptime
  - Configuration link
  - History chart (mini)
- Actions:
  - Edit
  - Restart
  - Remove
  - Close panel

### Interactive Features

- **Search**: Live filter as you type
- **Filter**: Combine multiple filters
- **Sort**: Multi-column sorting
- **Select**: Checkbox selection for bulk actions
- **Pagination**: Navigate pages
- **Details Panel**: Slide-in from right
- **Actions Menu**: Dropdown for device actions

---

## 6. Settings (`settings.html`)

**Purpose:** Configure application preferences, thresholds, and system settings.

**Viewport:** 1920x1080px (Desktop)

### Layout Structure

#### Tab Navigation (Top)
- 6 tabs (horizontal):
  1. Profile (active)
  2. Notifications
  3. Thresholds
  4. Building Info
  5. Users & Permissions
  6. System
- Tab height: 56px
- Active state: border-bottom 4px accent-primary

#### Tab 1: Profile
- User avatar (80x80px, placeholder)
- Form fields:
  - Full Name (input)
  - Email (input, disabled)
  - Phone (input)
  - Language (dropdown: English, Tiếng Việt)
  - Timezone (dropdown)
- Save Changes button (primary)
- Cancel button (secondary)

#### Tab 2: Notifications
- Section: Email Notifications
  - Toggle: AQI Alerts
  - Toggle: Daily Summary
  - Toggle: Device Offline
  - Toggle: Low Battery
- Section: Push Notifications
  - Toggle: Enable Push
  - Toggle: Critical Alerts Only
- Section: Notification Schedule
  - Time range picker (9:00 AM - 6:00 PM)
  - Days selector (Mon-Fri checkboxes)
- Save Settings button

#### Tab 3: Thresholds
- AQI Alert Thresholds
  - 14 parameters with input fields
  - Each row:
    - Parameter name
    - Warning threshold (input)
    - Critical threshold (input)
    - Unit label
  - Color preview swatch
- Examples:
  - CO₂: Warning 800 ppm, Critical 1000 ppm
  - PM2.5: Warning 35 µg/m³, Critical 55 µg/m³
  - Temp: Warning 28°C, Critical 32°C
- Reset to Defaults button
- Save Thresholds button

#### Tab 4: Building Info
- Building Details Form:
  - Building Name (input)
  - Address (textarea)
  - Total Floors (input: 5)
  - Total Sensors (display: 24)
- Floor Management Table:
  - Columns: Floor, Name, Sensors, Status
  - Rows: F1-F5
  - Actions: Edit, Add Floor
- Save Building Info button

#### Tab 5: Users & Permissions
- User Table:
  - Columns: Name, Email, Role, Status, Actions
  - Roles: Admin, Manager, Viewer
  - Status: Active, Inactive
- Add User button (top-right)
- Actions: Edit, Deactivate, Remove
- Role descriptions (bottom):
  - Admin: Full access
  - Manager: View + configure
  - Viewer: View only

#### Tab 6: System
- Data Settings:
  - Refresh Rate (dropdown: 1s, 2s, 5s, 10s)
  - Data Retention (dropdown: 30d, 90d, 1y, Forever)
- Display Settings:
  - Theme (dropdown: Dark, Light, Auto)
  - Date Format (dropdown: MM/DD/YYYY, DD/MM/YYYY)
  - Temperature Unit (toggle: °C / °F)
- Advanced:
  - WebSocket Status (indicator: Connected)
  - API Endpoint (input, display only)
  - API Key (masked, copy button)
- Danger Zone:
  - Export All Data (button)
  - Clear All Data (button, red)
  - Reset Application (button, red)

### Interactive Features

- **Tab Navigation**: Click to switch tabs
- **Form Validation**: Real-time validation
- **Toggle Switches**: Instant state change
- **Threshold Inputs**: Number validation
- **User Management**: CRUD operations
- **Danger Actions**: Confirmation modals

---

## Common Design Patterns

### Responsive Grid System

**Desktop (1920px):**
- 12-column grid, 32px gutter
- Cards: 4 cols each (3 per row)

**Tablet (768px):**
- 8-column grid, 24px gutter
- Cards: 4 cols each (2 per row)

**Mobile (375px):**
- 4-column grid, 16px gutter
- Cards: Full width (1 per row)

### Card Patterns

**Stat Card:**
```
┌─────────────────┐
│ Value (32px)    │
│ Label (12px)    │
│ Icon (optional) │
└─────────────────┘
```

**Parameter Card:**
```
┌─────────────────┐ ← 4px border-top
│ CO₂ (label)     │
│ 580 (value)     │
│ ppm (unit)      │
└─────────────────┘
```

**Alert Card:**
```
┌─────────────────┐ ← 4px left border
│ ⚠ Warning       │
│ Description     │
│ Time            │
└─────────────────┘
```

### Navigation Patterns

**Desktop:** Persistent left sidebar (240px)
**Tablet:** Collapsible drawer (triggered by hamburger)
**Mobile:** Bottom navigation bar (4 tabs) + drawer for secondary nav

### Empty States

- **No Data**: Illustration + message + CTA
- **Loading**: Skeleton loaders (animated)
- **Error**: Error message + retry button

---

## Color-Coding Logic

### AQI to Color Mapping

```javascript
function getAqiColor(value) {
  if (value <= 50) return '#00E400';      // Good
  if (value <= 100) return '#FFFF00';     // Moderate
  if (value <= 150) return '#FF7E00';     // USG
  if (value <= 200) return '#FF0000';     // Unhealthy
  if (value <= 300) return '#8F3F97';     // Very Unhealthy
  return '#7E0023';                       // Hazardous
}
```

### Parameter-Specific Thresholds

Each parameter has custom thresholds mapped to EPA AQI colors:

- **CO₂**: Good <800, Moderate 800-1000, USG 1000-1500, Unhealthy >1500
- **PM2.5**: Good <12, Moderate 12-35, USG 35-55, Unhealthy >55
- **Temp**: Good 20-26°C, Moderate 16-20 or 26-28, USG <16 or >28
- **Humid**: Good 40-60%, Moderate 30-40 or 60-70%, USG <30 or >70%

---

## File Reference

| Page | File Path | Viewport | Description |
|------|-----------|----------|-------------|
| Desktop Dashboard | `wireframes/index.html` | 1920x1080 | Main monitoring view |
| Mobile Dashboard | `wireframes/mobile.html` | 375x667 | Mobile-optimized dashboard |
| Historical Data | `wireframes/historical.html` | 1920x1080 | Trends & analytics |
| 3D Floor Map | `wireframes/3d-map.html` | 1920x1080 | Spatial visualization |
| Devices Management | `wireframes/devices.html` | 1920x1080 | Device CRUD operations |
| Settings | `wireframes/settings.html` | 1920x1080 | Configuration & preferences |

---

## Next Steps for Implementation

1. **Convert wireframes to React components** using design system tokens
2. **Integrate MUI v6** with custom rectangular theme (border-radius: 0)
3. **Implement real-time data** via WebSocket connections
4. **Add Three.js** for 3D floor map visualization
5. **Integrate Recharts/ECharts** for data visualization
6. **Add responsive breakpoints** for tablet and mobile views
7. **Implement accessibility** features (ARIA labels, keyboard nav)

---

**End of Wireframes Documentation**
