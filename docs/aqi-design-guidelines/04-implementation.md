# Implementation Guide

**Last Updated:** February 16, 2026

This document provides development guidelines, code patterns, and best practices for implementing the AQI Monitoring Dashboard.

---

## Tech Stack

### Frontend
- **Framework**: React 18.2+ with TypeScript
- **Build Tool**: Vite
- **UI Library**: MUI v6 (Material-UI)
- **State Management**: Zustand (global state) + TanStack Query (server state)
- **Charts**: Recharts or ECharts
- **3D Visualization**: Three.js
- **Real-time**: WebSocket
- **Styling**: CSS-in-JS (Emotion) + CSS Custom Properties

### Backend
- **Framework**: FastAPI (Python)
- **Database**: TimescaleDB (PostgreSQL extension)
- **Message Broker**: EMQX MQTT
- **Cache**: Redis
- **Auth**: Google OAuth 2.0

### Infrastructure
- **Containerization**: Docker Compose
- **Reverse Proxy**: Nginx

---

## CSS Architecture

### Custom Properties (CSS Variables)

**Global Setup:**
```css
/* styles/theme.css */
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
  --duration-data-update: 800ms;
  --ease-out: cubic-bezier(0, 0, 0.2, 1);
  --ease-in: cubic-bezier(0.4, 0, 1, 1);
  --ease-in-out: cubic-bezier(0.4, 0, 0.2, 1);
}

/* Global Resets */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: var(--font-primary);
  background: var(--bg-primary);
  color: var(--text-primary);
  line-height: 1.6;
}

/* Disable all border-radius globally */
* {
  border-radius: 0 !important;
}
```

### MUI v6 Custom Theme

**MUI Theme Configuration:**
```typescript
// src/theme/muiTheme.ts
import { createTheme } from '@mui/material/styles';

const theme = createTheme({
  palette: {
    mode: 'dark',
    primary: {
      main: '#00BCD4', // accent-primary
    },
    secondary: {
      main: '#E8EAED', // text-primary
    },
    background: {
      default: '#0A0E14', // bg-primary
      paper: '#1A1F2E',   // bg-secondary
    },
    text: {
      primary: '#E8EAED',
      secondary: '#A8AAAD',
      disabled: '#6C6E71',
    },
    success: {
      main: '#00E400', // aqi-good
    },
    warning: {
      main: '#FF7E00', // aqi-usg
    },
    error: {
      main: '#FF0000', // aqi-unhealthy
    },
  },
  typography: {
    fontFamily: "'Space Grotesk', 'Arial', sans-serif",
    h1: {
      fontSize: '32px',
      lineHeight: '40px',
      fontWeight: 700,
      letterSpacing: '-0.5px',
    },
    h2: {
      fontSize: '24px',
      lineHeight: '32px',
      fontWeight: 700,
      letterSpacing: '-0.25px',
    },
    body1: {
      fontSize: '14px',
      lineHeight: '20px',
    },
    button: {
      fontSize: '14px',
      fontWeight: 500,
      textTransform: 'none', // Disable uppercase
    },
  },
  shape: {
    borderRadius: 0, // NO ROUNDING
  },
  spacing: 4, // 4px base unit
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 0,
          padding: '12px 24px',
          minHeight: '44px',
          transition: 'background 150ms ease-out',
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 0,
          border: '1px solid #3D4556',
          boxShadow: 'none',
        },
      },
    },
    MuiTextField: {
      styleOverrides: {
        root: {
          '& .MuiOutlinedInput-root': {
            borderRadius: 0,
            '& fieldset': {
              borderColor: '#4E5566',
            },
          },
        },
      },
    },
  },
});

export default theme;
```

---

## React Component Patterns

### Functional Components with TypeScript

```typescript
// src/components/ParamCard.tsx
import React from 'react';

interface ParamCardProps {
  label: string;
  value: number;
  unit: string;
  aqiColor: string;
}

const ParamCard: React.FC<ParamCardProps> = ({ label, value, unit, aqiColor }) => {
  return (
    <div
      className="param-card"
      style={{ borderTopColor: aqiColor }}
    >
      <div className="param-label">{label}</div>
      <div className="param-value">{value}</div>
      <div className="param-unit">{unit}</div>
    </div>
  );
};

export default ParamCard;
```

### State Management with Zustand

```typescript
// src/stores/aqiStore.ts
import { create } from 'zustand';

interface AqiState {
  currentAqi: number;
  aqiCategory: string;
  parameters: Record<string, number>;
  updateAqi: (aqi: number) => void;
  updateParameter: (key: string, value: number) => void;
}

export const useAqiStore = create<AqiState>((set) => ({
  currentAqi: 0,
  aqiCategory: 'Good',
  parameters: {},

  updateAqi: (aqi) => set({
    currentAqi: aqi,
    aqiCategory: getAqiCategory(aqi),
  }),

  updateParameter: (key, value) => set((state) => ({
    parameters: { ...state.parameters, [key]: value },
  })),
}));

function getAqiCategory(aqi: number): string {
  if (aqi <= 50) return 'Good';
  if (aqi <= 100) return 'Moderate';
  if (aqi <= 150) return 'Unhealthy for Sensitive Groups';
  if (aqi <= 200) return 'Unhealthy';
  if (aqi <= 300) return 'Very Unhealthy';
  return 'Hazardous';
}
```

### Server State with TanStack Query

```typescript
// src/hooks/useRealtimeData.ts
import { useQuery } from '@tanstack/react-query';
import { useAqiStore } from '../stores/aqiStore';

interface SensorData {
  aqi: number;
  parameters: Record<string, number>;
  timestamp: string;
}

export const useRealtimeData = (deviceId: string) => {
  const updateAqi = useAqiStore((state) => state.updateAqi);

  return useQuery({
    queryKey: ['sensor-data', deviceId],
    queryFn: async () => {
      const response = await fetch(`/api/sensors/${deviceId}/latest`);
      const data: SensorData = await response.json();

      // Update Zustand store
      updateAqi(data.aqi);

      return data;
    },
    refetchInterval: 2000, // Poll every 2 seconds
    staleTime: 1000,
  });
};
```

---

## Real-time Data Handling

### WebSocket Connection

```typescript
// src/services/websocket.ts
import { useEffect } from 'react';
import { useAqiStore } from '../stores/aqiStore';

export const useWebSocket = (url: string) => {
  const updateAqi = useAqiStore((state) => state.updateAqi);
  const updateParameter = useAqiStore((state) => state.updateParameter);

  useEffect(() => {
    const ws = new WebSocket(url);

    ws.onopen = () => {
      console.log('WebSocket connected');
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);

      if (data.type === 'aqi_update') {
        updateAqi(data.value);
      } else if (data.type === 'parameter_update') {
        updateParameter(data.parameter, data.value);
      }
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    ws.onclose = () => {
      console.log('WebSocket disconnected');
      // Implement reconnection logic
    };

    return () => {
      ws.close();
    };
  }, [url, updateAqi, updateParameter]);
};
```

### Usage in Component

```typescript
// src/pages/Dashboard.tsx
import { useWebSocket } from '../services/websocket';

const Dashboard: React.FC = () => {
  // Connect to WebSocket
  useWebSocket('ws://localhost:8000/ws/sensors');

  // Access real-time data from Zustand store
  const currentAqi = useAqiStore((state) => state.currentAqi);
  const parameters = useAqiStore((state) => state.parameters);

  return (
    <div className="dashboard">
      <AqiGauge value={currentAqi} />
      <ParameterGrid parameters={parameters} />
    </div>
  );
};
```

---

## Performance Optimization

### Code Splitting

```typescript
// src/App.tsx
import { lazy, Suspense } from 'react';

// Lazy load pages
const Dashboard = lazy(() => import('./pages/Dashboard'));
const Historical = lazy(() => import('./pages/Historical'));
const Map3D = lazy(() => import('./pages/Map3D'));
const Devices = lazy(() => import('./pages/Devices'));
const Settings = lazy(() => import('./pages/Settings'));

function App() {
  return (
    <Suspense fallback={<LoadingSpinner />}>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/historical" element={<Historical />} />
        <Route path="/map" element={<Map3D />} />
        <Route path="/devices" element={<Devices />} />
        <Route path="/settings" element={<Settings />} />
      </Routes>
    </Suspense>
  );
}
```

### Memoization

```typescript
import { memo, useMemo } from 'react';

// Memoize expensive calculations
const ExpensiveComponent = memo(({ data }) => {
  const processedData = useMemo(() => {
    return expensiveCalculation(data);
  }, [data]);

  return <div>{processedData}</div>;
});
```

### Virtual Scrolling (for large tables)

```typescript
import { FixedSizeList } from 'react-window';

const DeviceTable: React.FC = ({ devices }) => {
  return (
    <FixedSizeList
      height={600}
      itemCount={devices.length}
      itemSize={60}
      width="100%"
    >
      {({ index, style }) => (
        <div style={style}>
          <DeviceRow device={devices[index]} />
        </div>
      )}
    </FixedSizeList>
  );
};
```

---

## Accessibility Implementation

### ARIA Labels

```typescript
const IconButton: React.FC = ({ icon, onClick }) => {
  return (
    <button
      className="btn-icon"
      onClick={onClick}
      aria-label="Refresh data"
    >
      {icon}
    </button>
  );
};
```

### Keyboard Navigation

```typescript
const ParamCard: React.FC = ({ label, value, onClick }) => {
  return (
    <div
      className="param-card"
      onClick={onClick}
      onKeyPress={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          onClick();
        }
      }}
      tabIndex={0}
      role="button"
      aria-label={`${label}: ${value}`}
    >
      {/* Content */}
    </div>
  );
};
```

### Live Regions for Real-time Updates

```typescript
const AqiGauge: React.FC = ({ value }) => {
  return (
    <div
      className="gauge-column"
      role="status"
      aria-live="polite"
      aria-atomic="true"
    >
      <div className="gauge-value">{value}</div>
      <div className="gauge-category">{getAqiCategory(value)}</div>
    </div>
  );
};
```

---

## Testing

### Unit Tests (Vitest)

```typescript
// src/utils/aqiCalculator.test.ts
import { describe, it, expect } from 'vitest';
import { getAqiColor, getAqiCategory } from './aqiCalculator';

describe('AQI Calculator', () => {
  it('returns correct color for Good AQI', () => {
    expect(getAqiColor(25)).toBe('#00E400');
  });

  it('returns correct category for Moderate AQI', () => {
    expect(getAqiCategory(75)).toBe('Moderate');
  });
});
```

### Component Tests (React Testing Library)

```typescript
// src/components/ParamCard.test.tsx
import { render, screen } from '@testing-library/react';
import ParamCard from './ParamCard';

test('renders parameter card with correct values', () => {
  render(
    <ParamCard
      label="CO₂"
      value={580}
      unit="ppm"
      aqiColor="#00E400"
    />
  );

  expect(screen.getByText('CO₂')).toBeInTheDocument();
  expect(screen.getByText('580')).toBeInTheDocument();
  expect(screen.getByText('ppm')).toBeInTheDocument();
});
```

### E2E Tests (Playwright)

```typescript
// tests/dashboard.spec.ts
import { test, expect } from '@playwright/test';

test('dashboard displays real-time AQI', async ({ page }) => {
  await page.goto('http://localhost:3000');

  // Check AQI gauge is visible
  await expect(page.locator('.gauge-column')).toBeVisible();

  // Check AQI value is displayed
  const aqiValue = await page.locator('.gauge-value').textContent();
  expect(Number(aqiValue)).toBeGreaterThanOrEqual(0);
});
```

---

## File Structure

```
src/
├── components/           # Reusable UI components
│   ├── AqiGauge.tsx
│   ├── ParamCard.tsx
│   ├── DeviceTable.tsx
│   └── ...
├── pages/               # Page components
│   ├── Dashboard.tsx
│   ├── Historical.tsx
│   ├── Map3D.tsx
│   ├── Devices.tsx
│   └── Settings.tsx
├── stores/              # Zustand stores
│   ├── aqiStore.ts
│   ├── deviceStore.ts
│   └── ...
├── hooks/               # Custom React hooks
│   ├── useRealtimeData.ts
│   ├── useWebSocket.ts
│   └── ...
├── services/            # API services
│   ├── api.ts
│   ├── websocket.ts
│   └── ...
├── utils/               # Utility functions
│   ├── aqiCalculator.ts
│   ├── formatters.ts
│   └── ...
├── styles/              # Global styles
│   ├── theme.css
│   └── global.css
├── theme/               # MUI theme
│   └── muiTheme.ts
└── App.tsx              # Main app component
```

---

## Environment Variables

```env
# .env
VITE_API_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000/ws
VITE_GOOGLE_CLIENT_ID=your-google-client-id
```

---

## Build & Deployment

### Development

```bash
npm install
npm run dev
```

### Production Build

```bash
npm run build
npm run preview
```

### Docker

```dockerfile
# Dockerfile
FROM node:18-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

---

## Code Quality Tools

### ESLint Configuration

```json
{
  "extends": [
    "eslint:recommended",
    "plugin:react/recommended",
    "plugin:@typescript-eslint/recommended"
  ],
  "rules": {
    "no-console": "warn",
    "react/prop-types": "off",
    "@typescript-eslint/explicit-module-boundary-types": "off"
  }
}
```

### Prettier Configuration

```json
{
  "semi": true,
  "singleQuote": true,
  "tabWidth": 2,
  "trailingComma": "es5",
  "printWidth": 100
}
```

---

## Best Practices

### Component Design
- Use functional components with hooks
- Keep components small and focused
- Extract reusable logic into custom hooks
- Use TypeScript for type safety

### State Management
- Use Zustand for global state
- Use TanStack Query for server state
- Avoid prop drilling with context/stores
- Keep state as local as possible

### Performance
- Lazy load routes and heavy components
- Memoize expensive calculations
- Use virtual scrolling for large lists
- Optimize WebSocket reconnection logic

### Accessibility
- Use semantic HTML
- Add ARIA labels to interactive elements
- Ensure keyboard navigation works
- Test with screen readers

### Security
- Sanitize user inputs
- Validate API responses
- Use HTTPS in production
- Implement rate limiting on WebSocket

---

**End of Implementation Guide**
