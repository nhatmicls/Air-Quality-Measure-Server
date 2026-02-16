# React Real-Time Dashboard Patterns for Air Quality Monitoring

**Report Date:** February 15, 2026
**Research Focus:** Modern React patterns for real-time air quality dashboards with 14 metrics per sensor, WebSocket integration, and multiple AQI standards support.

---

## 1. Recommended Tech Stack

### State Management: Zustand (Primary)
**Choice:** Zustand is default for modern SaaS/dashboards in 2025. Lightweight, zero boilerplate, no Context providers required, excellent for real-time data handling combined with React Query or SWR.
- Alternative: Redux Toolkit for enterprise-grade predictability with centralized store
- Use Context API only for localized state (alerts, modals)

### Real-Time Data: React Query + WebSockets
Combine `react-use-websocket` hook with React Query's `useQuery` for dual capability:
- WebSocket for real-time metric streams
- React Query for caching, synchronization, background refetching
- Automatic reconnection via `react-use-websocket` built-in logic

### Charting: Recharts (Primary) + ECharts (Dense Data)
- **Recharts:** Drop-in, batteries-included for time-series. SVG-based, animated, responsive.
- **ECharts (echarts-for-react):** For handling 1000+ data points per sensor via WebGL rendering + lazy loading
- **D3.js:** Only if custom interactive visualizations required (steeper curve)

### UI Components: Material UI (MUI) v6
Implements Material Design with rectangular aesthetic, extensive component library, strong 2025 support. Customize themes for AQI color palette.

### Virtual Scrolling: React-Window
For scrolling 50+ sensors in list view. Use `FixedSizeList` with overscanCount=5 for smooth scrolling. Pair with `React.memo` on list items.

---

## 2. WebSocket Hook Implementation

```javascript
// useAirQualityWebSocket.js - Custom Hook Pattern
import { useWebSocket } from 'react-use-websocket';
import { useCallback, useRef } from 'react';

export const useAirQualityWebSocket = (sensorId, onMetricsUpdate) => {
  const messageHistory = useRef([]);

  const { sendJsonMessage, getWebSocketState, readyState } = useWebSocket(
    `wss://api.example.com/sensors/${sensorId}`,
    {
      onOpen: () => console.log('Connected'),
      onMessage: (event) => {
        const data = JSON.parse(event.data);
        messageHistory.current = [...messageHistory.current, data];
        onMetricsUpdate(data);
      },
      onError: (e) => console.error('WS Error:', e),
      shouldReconnect: (closeEvent) => true, // Auto-reconnect
      reconnectInterval: 3000,
      retryCount: 5,
    }
  );

  const sendMetricQuery = useCallback((query) => {
    sendJsonMessage({ type: 'query', payload: query });
  }, [sendJsonMessage]);

  return { sendMetricQuery, readyState, history: messageHistory.current };
};
```

**Key Patterns:**
- Use `useCallback` to memoize handlers, preventing re-renders
- `useRef` for persistent message history without re-renders
- Set reconnection logic server-side with exponential backoff
- Handle message parsing errors gracefully

---

## 3. Dashboard Layout Architecture

### Recommended Structure
```
Dashboard Layout (CSS Grid or React-Grid-Layout)
├── Header (SensorSelector, TimeRangeFilter, ExportButton)
├── Toolbar (AQI StandardToggle, AlertsPanel, ComparisonMode)
├── KPI Cards Row (Current AQI, PM2.5, PM10, NO₂ – 4-6 cards)
├── Main Content Grid (2-3 columns on desktop)
│   ├── TimeSeriesChart (Recharts: PM2.5, PM10 trends)
│   ├── AirPollutantGauge (ECharts: Real-time speed dial)
│   ├── PollutantHeatmap (14 metrics table with color coding)
│   └── ComparativeAnalysis (Multi-sensor overlay charts)
└── Footer (Data Source, LastUpdateTime, Status Indicators)
```

### Responsive Breakpoints (MUI Grid)
- **XS (0-600px):** Stack vertically, 1 chart column, hide non-essential metrics
- **SM (600-960px):** 2 columns, simplified table
- **MD (960px+):** 3 columns, full data table, dual charts

Use `React-Grid-Layout` for drag-resizable widgets with persistent localStorage state.

---

## 4. Data Visualization Patterns

### AQI Color Mapping Standard
```javascript
const AQI_COLORS = {
  Good: '#1DB954',           // 0-50 (EPA Green)
  Moderate: '#FFDE32',       // 51-100 (Yellow)
  USG: '#FF6E40',            // 101-150 (Orange, Unhealthy Sensitive Groups)
  Unhealthy: '#EF0000',      // 151-200 (Red)
  VeryUnhealthy: '#8F3F97',  // 201-300 (Purple)
  Hazardous: '#7E0023'       // 301+ (Maroon)
};

// Support multiple standards (EPA, EU CAQI, WHO)
const getColorByStandard = (value, standard) => {
  const standards = { EPA: AQI_COLORS, CAQI: EU_CAQI_COLORS, WHO: WHO_COLORS };
  return standards[standard][getRangeKey(value)];
};
```

### 14-Metrics Display Strategy
1. **KPI Cards (Top 4-6):** PM2.5, PM10, O₃, NO₂, CO, SO₂
2. **Time-Series Chart:** 2-3 pollutants (user-selectable via checkboxes)
3. **Data Table:** All 14 metrics with sparklines, last-update timestamps
4. **Gauges:** 4 critical metrics (analog dials, color-coded sectors)
5. **Heatmap/Sparklines:** 14 metrics historical distribution

---

## 5. Performance Optimization Strategies

### Memoization (React 19 Compiler Era)
```javascript
// Legacy approach (still valid pre-compiler)
const MetricCard = React.memo(({ metric, value, trend }) => {
  return <Card>{metric}: {value}</Card>;
});

// React Compiler (2025+) optimizes automatically
// No manual memo needed for pure props
const MetricCard = ({ metric, value, trend }) => {
  return <Card>{metric}: {value}</Card>;
};
```

**Key Rules:**
- Use `React.memo` on metric cards (prevent re-render on parent updates)
- Memoize WebSocket callbacks with `useCallback` (dependency array critical)
- Use `useMemo` only for expensive calculations (format dates, compute derived stats)
- Profile before optimizing: avoid premature `useMemo`/`useCallback` overhead

### Real-Time Update Batching
```javascript
// Debounce metrics updates to avoid 100+ re-renders/sec
import { useDebouncedValue } from '@custom/hooks';

const { debouncedMetrics, isUpdating } = useDebouncedValue(metrics, 300);
// Renders only when debounce interval completes
```

### Virtual Scrolling Metrics Table
```javascript
import { FixedSizeList } from 'react-window';

<FixedSizeList
  height={600}
  itemCount={sensors.length}
  itemSize={60}
  overscanCount={5}
>
  {({ index, style }) => (
    <SensorRow
      sensor={sensors[index]}
      style={style}
      metrics={metricsData[index]}
    />
  )}
</FixedSizeList>
```

---

## 6. Export Functionality

### CSV/JSON Export
```javascript
// react-csv library
import { CSVLink } from 'react-csv';

const exportData = (metrics, format) => {
  if (format === 'csv') {
    return <CSVLink data={metrics} filename={`metrics-${Date.now()}.csv`} />;
  }

  if (format === 'json') {
    const blob = new Blob([JSON.stringify(metrics)], { type: 'application/json' });
    downloadBlob(blob, `metrics-${Date.now()}.json`);
  }
};

// PDF Export via jsPDF
import jsPDF from 'jspdf';
const doc = new jsPDF();
doc.text('Air Quality Report', 10, 10);
doc.save('report.pdf');
```

**Best Practice:** Server-side export for large datasets (>10K rows) via dedicated API endpoint.

---

## 7. Browser Notifications API

```javascript
// Request permission on first dashboard load
useEffect(() => {
  if ('Notification' in window && Notification.permission === 'default') {
    Notification.requestPermission().then(permission => {
      if (permission === 'granted') {
        console.log('Notifications enabled');
      }
    });
  }
}, []);

// Trigger alerts when AQI exceeds threshold
const sendHealthAlert = useCallback((sensorId, aqiValue) => {
  if (Notification.permission === 'granted') {
    new Notification('Air Quality Alert', {
      body: `${sensorId}: AQI ${aqiValue} - Unhealthy for sensitive groups`,
      icon: '/alert-icon.png',
      tag: `aq-alert-${sensorId}`, // Prevent duplicate notifications
    });
  }
}, []);
```

**Considerations:**
- Permissions are per-browser (Chrome ≠ Safari)
- Request only on user interaction (button click)
- Use `tag` property to deduplicate alerts

---

## 8. Key Libraries & Versions (2025)

| Category | Library | Version | Note |
|----------|---------|---------|------|
| State Management | zustand | ^4.4.0 | Recommended primary choice |
| WebSocket | react-use-websocket | ^4.5.0+ | Built-in reconnection |
| Charts | recharts | ^2.10.0+ | Time-series, responsive |
| Charts (Dense) | echarts-for-react | ^3.0.0+ | WebGL for 1000+ points |
| UI Components | @mui/material | ^6.0.0+ | Material Design 3 |
| Virtual List | react-window | ^1.8.10+ | Fixed/variable sized |
| Grid Layout | react-grid-layout | ^1.4.0+ | Draggable widgets |
| CSV Export | react-csv | ^2.2.0+ | CSVLink component |
| PDF Export | jspdf | ^2.5.0+ | Lightweight alternative |
| Notifications | (Native API) | Browser | No dependency needed |
| HTTP Client | axios + React Query | ^1.45.0 | Caching + sync |

---

## 9. Performance Targets

- **Metric Update Latency:** <100ms (WebSocket + DOM update)
- **Chart Re-render:** <16ms per frame (60fps smooth)
- **List Scroll (1000 sensors):** 60fps smooth via virtual scrolling
- **Initial Load:** <3s (code split dashboard chunks)
- **Bundle Size:** <350KB gzipped (MUI + Recharts + Zustand)

---

## 10. Code Architecture Summary

**Folder Structure:**
```
src/
├── hooks/
│   ├── useAirQualityWebSocket.js
│   ├── useMetricsStore.js (Zustand)
│   └── useAQIColors.js
├── components/
│   ├── Dashboard/ (Main container, splits into sub-components)
│   ├── MetricCard.js (Memoized)
│   ├── TimeSeriesChart.js
│   ├── MetricsTable.js (Virtual scrolling)
│   └── AlertPanel.js
├── services/
│   ├── websocketService.js
│   ├── aqiService.js (Calculation logic)
│   └── exportService.js
└── theme/
    └── aqiColorPalette.js
```

**Functional Component Pattern:**
- Use hooks exclusively (no class components)
- Extract business logic into custom hooks
- Use Zustand for global metrics state
- Context only for UI preferences (theme, language)
- Lazy-load dashboard sections via `React.lazy()` + `Suspense`

---

## Unresolved Questions

1. **Specific AQI standards mix:** Will dashboard support all three (EPA, EU CAQI, WHO) or primarily EPA with toggle?
2. **Sensor count scale:** What's typical range (5 sensors or 500+)? Impacts virtual scrolling necessity.
3. **Historical data retention:** Store all 14 metrics or subset? Impacts database schema.
4. **Real-time frequency:** Metrics push every 1s, 5s, or 30s? Affects debounce strategy.
5. **Mobile app planned:** Native React Native or PWA? Changes responsive breakpoint strategy.

---

## Sources

- [Zustand State Management](https://github.com/pmndrs/zustand)
- [Zustand vs Redux 2025](https://www.edstem.com/blog/zustand-vs-redux-why-simplicity-wins-in-modern-react-state-management/)
- [react-use-websocket Documentation](https://github.com/robtaussig/react-use-websocket)
- [WebSockets with React Guide](https://ably.com/blog/websockets-react-tutorial)
- [Recharts Library](https://github.com/recharts/recharts)
- [Best React Chart Libraries 2025](https://blog.logrocket.com/best-react-chart-libraries-2025/)
- [ECharts for React](https://echarts.apache.org/en/option.html)
- [React Virtual Scrolling - react-window](https://web.dev/articles/virtualize-long-lists-react-window/)
- [Air Quality Index Standards](https://aqicn.org/scale/)
- [EPA AQI Basics](https://www.airnow.gov/aqi/aqi-basics/)
- [react-csv Export Library](https://github.com/react-csv/react-csv)
- [Export Data in React](https://theroadtoenterprise.com/blog/how-to-download-csv-and-json-files-in-react)
- [Browser Notification API - MDN](https://developer.mozilla.org/en-US/docs/Web/API/Notification/requestPermission_static)
- [React Performance Optimization 2025](https://www.debugbear.com/blog/react-usememo-usecallback)
- [React Compiler 2025](https://isitdev.com/react-19-compiler-usememo-usecallback-dead-2025/)
- [React-Grid-Layout Dashboard](https://github.com/react-grid-layout/react-grid-layout)
- [Material UI React Components](https://mui.com/)
- [React Dashboard Best Practices](https://medium.com/@mohdkhan.mk99/interactive-dashboards-recharts-react-grid-layout-a12952bbd0e0)

