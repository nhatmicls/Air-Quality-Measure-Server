# Material-UI Implementation Guide: Rectangular/Brutalist Dashboard

Quick reference for implementing the design system in Material-UI.

---

## Theme Configuration

```tsx
import { createTheme, ThemeProvider } from '@mui/material/styles';

const darkTheme = createTheme({
  palette: {
    mode: 'dark',
    background: {
      default: '#0A0A0A',
      paper: '#121212',
    },
    text: {
      primary: '#E8E8E8',
      secondary: '#A0A0A0',
    },
    primary: {
      main: '#1E88E5',
    },
    success: {
      main: '#00E400',
    },
    warning: {
      main: '#FF7E00',
    },
    error: {
      main: '#FF0000',
    },
    divider: '#2C2C2C',
  },
  typography: {
    fontFamily: [
      'Roboto',
      '-apple-system',
      'BlinkMacSystemFont',
      '"Segoe UI"',
      'sans-serif',
    ].join(','),
    h1: {
      fontSize: '32px',
      fontWeight: 700,
      lineHeight: 1.2,
    },
    h2: {
      fontSize: '24px',
      fontWeight: 600,
      lineHeight: 1.3,
    },
    h3: {
      fontSize: '14px',
      fontWeight: 500,
      lineHeight: 1.5,
    },
    h4: {
      fontSize: '28px',
      fontWeight: 700,
      lineHeight: 1.0,
    },
    body1: {
      fontSize: '14px',
      fontWeight: 400,
      lineHeight: 1.5,
    },
    body2: {
      fontSize: '12px',
      fontWeight: 400,
      lineHeight: 1.4,
    },
  },
  components: {
    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: 'none', // Remove gradient
          borderRadius: 0,         // Rectangular
          border: '1px solid #2C2C2C',
        },
      },
    },
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 0,
          textTransform: 'uppercase',
          fontSize: '14px',
          fontWeight: 600,
        },
        contained: {
          boxShadow: 'none',
          '&:hover': {
            boxShadow: '0 2px 4px rgba(0, 0, 0, 0.3)',
          },
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 0,
          border: '1px solid #2C2C2C',
          boxShadow: '0px 1px 3px rgba(0, 0, 0, 0.5)',
        },
      },
    },
  },
});

export default function App() {
  return (
    <ThemeProvider theme={darkTheme}>
      {/* Dashboard content */}
    </ThemeProvider>
  );
}
```

---

## Component Patterns

### Metric Card

```tsx
import { Card, CardContent, Typography, Box } from '@mui/material';

function MetricCard({ label, value, unit, status, trend }) {
  const aiqColor = {
    'good': '#00E400',
    'moderate': '#FFFF00',
    'unhealthy-sensitive': '#FF7E00',
    'unhealthy': '#FF0000',
    'very-unhealthy': '#8F3F97',
    'hazardous': '#7E0023',
  }[status] || '#1E88E5';

  return (
    <Card sx={{ p: 3, minHeight: 200, display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
      <Box>
        <Typography variant="h3" sx={{ fontWeight: 500, mb: 1 }}>
          {label}
        </Typography>
      </Box>

      <Box sx={{ textAlign: 'center', py: 2 }}>
        <Typography
          variant="h4"
          sx={{ color: aiqColor, fontWeight: 700, mb: 0.5 }}
        >
          {value}
        </Typography>
        <Typography variant="body2" sx={{ color: '#A0A0A0' }}>
          {unit}
        </Typography>
      </Box>

      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Typography variant="body2" sx={{ fontWeight: 600, textTransform: 'uppercase' }}>
          {status}
        </Typography>
        <Typography variant="body2" sx={{ color: trend > 0 ? '#FF0000' : '#00E400' }}>
          {trend > 0 ? '↑' : '↓'} {Math.abs(trend)}%
        </Typography>
      </Box>
    </Card>
  );
}
```

### Chart Card

```tsx
import { Card, CardContent, Typography, Box } from '@mui/material';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, ResponsiveContainer } from 'recharts';

function ChartCard({ title, data }) {
  return (
    <Card sx={{ p: 3, minHeight: 280 }}>
      <Typography variant="h3" sx={{ fontWeight: 500, mb: 2 }}>
        {title}
      </Typography>
      <ResponsiveContainer width="100%" height={200}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#454545" />
          <XAxis stroke="#A0A0A0" tick={{ fontSize: 11 }} />
          <YAxis stroke="#A0A0A0" tick={{ fontSize: 11 }} />
          <Line type="monotone" dataKey="value" stroke="#00E400" dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </Card>
  );
}
```

### Status Badge

```tsx
import { Chip } from '@mui/material';

function StatusBadge({ status }) {
  const colors = {
    'good': { bg: '#E8F5E9', text: '#2E7D32' },
    'moderate': { bg: '#FFFDE7', text: '#F57F17' },
    'unhealthy': { bg: '#FFEBEE', text: '#C62828' },
  };

  const color = colors[status] || colors.good;

  return (
    <Chip
      label={status.toUpperCase()}
      sx={{
        backgroundColor: color.bg,
        color: color.text,
        fontWeight: 600,
        fontSize: '11px',
        height: 'auto',
        p: '6px 12px',
        borderRadius: '2px',
      }}
    />
  );
}
```

### Dashboard Grid Layout

```tsx
import { Container, Grid, Box } from '@mui/material';

function Dashboard() {
  return (
    <Container maxWidth="xl" sx={{ py: 4 }}>
      {/* Header */}
      <Box sx={{ mb: 3 }}>
        <Typography variant="h1">Air Quality Monitoring</Typography>
      </Box>

      {/* Metric Cards Grid (8px = spacing={2} in MUI) */}
      <Grid container spacing={2}>
        {/* Large card (2 cols) */}
        <Grid item xs={12} sm={6} md={6}>
          <MetricCard label="AQI" value={87} unit="points" status="good" trend={-2} />
        </Grid>

        {/* Regular cards (1 col each) */}
        <Grid item xs={12} sm={6} md={3}>
          <MetricCard label="PM2.5" value={34} unit="µg/m³" status="moderate" trend={5} />
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <MetricCard label="PM10" value={45} unit="µg/m³" status="good" trend={-1} />
        </Grid>

        {/* Chart cards */}
        <Grid item xs={12} md={6}>
          <ChartCard title="24h Trend" data={trendData} />
        </Grid>

        <Grid item xs={12} md={6}>
          <ChartCard title="Comparison" data={comparisonData} />
        </Grid>
      </Grid>
    </Container>
  );
}
```

---

## Spacing Reference

| MUI Spacing | Pixels | Usage |
|-----------|--------|-------|
| spacing={1} | 8px | Compact spacing |
| spacing={2} | 16px | Standard gap between cards |
| spacing={3} | 24px | Section spacing, card padding |
| spacing={4} | 32px | Large section spacing |

**Apply to Grid:**
```tsx
<Grid container spacing={2}> {/* 16px gap */}
  <Grid item xs={12} md={6}>...</Grid>
</Grid>
```

**Apply to Box/Card:**
```tsx
<Box sx={{ p: 3 }}> {/* 24px padding */}
  Content
</Box>
```

---

## Typography Variants

```tsx
// Page title
<Typography variant="h1">Air Quality Monitoring</Typography>

// Section header
<Typography variant="h2">Today's Metrics</Typography>

// Card label
<Typography variant="h3">Metric Label</Typography>

// Metric value
<Typography variant="h4">87</Typography>

// Body text
<Typography variant="body1">Last updated 2 min ago</Typography>

// Small text
<Typography variant="body2">Updated every 5 min</Typography>
```

---

## Dark Mode Toggle

```tsx
import { useEffect, useState } from 'react';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import { IconButton, Box } from '@mui/material';
import { Brightness4, Brightness7 } from '@mui/icons-material';

function App() {
  const [darkMode, setDarkMode] = useState(() => {
    return localStorage.getItem('darkMode') !== 'false';
  });

  useEffect(() => {
    localStorage.setItem('darkMode', darkMode);
  }, [darkMode]);

  const theme = createTheme({
    palette: {
      mode: darkMode ? 'dark' : 'light',
      // ... theme config
    },
  });

  return (
    <ThemeProvider theme={theme}>
      <Box sx={{ position: 'absolute', top: 16, right: 16 }}>
        <IconButton onClick={() => setDarkMode(!darkMode)}>
          {darkMode ? <Brightness7 /> : <Brightness4 />}
        </IconButton>
      </Box>
      {/* Dashboard content */}
    </ThemeProvider>
  );
}
```

---

## Responsive Breakpoints

```tsx
// MUI breakpoints (default)
// xs: 0px
// sm: 600px
// md: 960px
// lg: 1280px
// xl: 1920px

// Usage in Grid
<Grid item xs={12} sm={6} md={4} lg={3}>
  {/*
    - Mobile (xs): full width (12 cols)
    - Tablet (sm): half width (6 cols)
    - Desktop (md): 1/3 width (4 cols)
    - Large (lg): 1/4 width (3 cols)
  */}
</Grid>
```

---

## Color Helper Functions

```tsx
const AQI_COLORS = {
  good: '#00E400',
  moderate: '#FFFF00',
  unhealthySensitive: '#FF7E00',
  unhealthy: '#FF0000',
  veryUnhealthy: '#8F3F97',
  hazardous: '#7E0023',
};

function getAQIColor(value) {
  if (value <= 50) return AQI_COLORS.good;
  if (value <= 100) return AQI_COLORS.moderate;
  if (value <= 150) return AQI_COLORS.unhealthySensitive;
  if (value <= 200) return AQI_COLORS.unhealthy;
  if (value <= 300) return AQI_COLORS.veryUnhealthy;
  return AQI_COLORS.hazardous;
}

function getAQIStatus(value) {
  if (value <= 50) return 'good';
  if (value <= 100) return 'moderate';
  if (value <= 150) return 'unhealthy-sensitive';
  if (value <= 200) return 'unhealthy';
  if (value <= 300) return 'very-unhealthy';
  return 'hazardous';
}
```

---

## Performance Optimization

### Lazy Load Cards
```tsx
import { Suspense } from 'react';
import { Box, Skeleton } from '@mui/material';

function Dashboard() {
  return (
    <Grid container spacing={2}>
      <Suspense fallback={<Box sx={{ p: 3 }}><Skeleton variant="rectangular" height={200} /></Box>}>
        <MetricCard {...props} />
      </Suspense>
    </Grid>
  );
}
```

### Memoize Components
```tsx
import { memo } from 'react';

const MetricCard = memo(function MetricCard(props) {
  return (/* card JSX */);
});
```

---

## Testing Card Layouts

```tsx
// Test spacing alignment
<Grid container spacing={2}>
  {[1, 2, 3, 4, 5, 6].map((i) => (
    <Grid item xs={12} sm={6} md={4} key={i}>
      <Box sx={{
        border: '1px solid #2C2C2C',
        p: 3,
        minHeight: 200,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}>
        Card {i}
      </Box>
    </Grid>
  ))}
</Grid>
```

---

## Build-Time Font Loading

In `pages/_document.tsx` (Next.js) or main entry point:

```tsx
import { Roboto, Open_Sans } from 'next/font/google';

const roboto = Roboto({
  weight: ['300', '400', '500', '600', '700'],
  subsets: ['latin'],
  display: 'swap',
});

const openSans = Open_Sans({
  weight: ['400', '600'],
  subsets: ['latin'],
  display: 'swap',
});

export default function RootLayout({ children }) {
  return (
    <html lang="en" className={`${roboto.variable} ${openSans.variable}`}>
      <body>{children}</body>
    </html>
  );
}
```

Then in CSS:
```css
:root {
  --font-roboto: var(--roboto-font-family);
  --font-open-sans: var(--open-sans-font-family);
}
```
