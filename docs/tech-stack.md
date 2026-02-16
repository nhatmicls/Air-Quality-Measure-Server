# Air Quality Monitoring System - Tech Stack

**Last Updated:** 2026-02-16
**Version:** 1.0
**Project Phase:** Initial Bootstrap

---

## Overview

Air quality monitoring platform supporting 5-10 sensors initially, scaling to 100-1000 sensors. Monitors 14 metrics (PM2.5, PM10, CO2, CO, NO2, O3, SO2, CH4, C3H8, H2S, NH3, H2, temperature, humidity, pressure) with variable sampling rates (1sec indoor/sensitive, 10min outdoor) and multi-standard AQI calculations (US EPA, EU CAQI, WHO).

---

## Architecture Components

### Backend Stack

**Runtime & Framework**
- **Python 3.11+** - Backend runtime
- **FastAPI 0.109+** - Async web framework
  - Auto-generated OpenAPI docs
  - Native WebSocket support
  - Pydantic v2 for validation
  - Type hints for IDE support

**MQTT Integration**
- **fastapi-mqtt 2.0+** - FastAPI lifespan integration
  - OR **aiomqtt 2.0+** - Lightweight async MQTT client
  - QoS 1 for guaranteed delivery
  - Async message handling

**Database & ORM**
- **TimescaleDB 2.14+** (PostgreSQL extension)
  - Hypertables for time-series data
  - Continuous aggregates (hourly/daily)
  - Compression after 7 days (90%+ reduction)
  - 1-year retention policy
- **asyncpg 0.29+** - Async PostgreSQL driver
- **SQLAlchemy 2.0+** - ORM with async support

**Authentication & Authorization**
- **authlib 1.3+** - OAuth2/Google Sign-In
- **python-jose 3.3+** - JWT token handling
- **passlib 1.7+** - Password hashing (bcrypt)
- **RBAC**: Admin, Mod, Owner, Viewer (Phase 2)

**Background Tasks**
- **Celery 5.3+** - Distributed task queue (optional)
- **Redis 7.2+** - Message broker & cache

**Monitoring & Logging**
- **structlog 24.1+** - Structured logging
- **prometheus-fastapi-instrumentator 7.0+** - Metrics

### Frontend Stack

**Core Framework**
- **React 18.2+** - UI library
- **TypeScript 5.3+** - Type safety
- **Vite 5.0+** - Build tool & dev server

**State Management**
- **Zustand 4.5+** - Lightweight state management
  - Zero boilerplate vs Redux
  - <1KB gzipped
- **TanStack Query 5.17+** (React Query)
  - Server state caching
  - Auto-refetch & invalidation

**Real-Time Communication**
- **react-use-websocket 4.8+** - WebSocket hook
  - Auto-reconnection (exponential backoff)
  - Heartbeat support

**Data Visualization**
- **Recharts 2.10+** - Primary charting library
  - Composable, responsive charts
  - Time-series line charts
- **Apache ECharts 5.5+** - High-density data (1000+ points)
  - WebGL rendering for performance
- **react-gauge-chart 0.4+** - Gauge visualizations

**UI Components**
- **Material-UI (MUI) v6** - Component library
  - Rectangular design system
  - Responsive grid system
  - Theme customization
- **react-window 1.8+** - Virtual scrolling (100+ sensors)

**Export & Notifications**
- **react-csv 2.2+** - CSV export
- **jsPDF 2.5+** - PDF generation
- **Browser Notification API** - Native push notifications

### Infrastructure Stack

**Containerization**
- **Docker 25+** - Container runtime
- **Docker Compose 2.24+** - Multi-container orchestration
  - Dev: Hot reload, code volumes
  - Prod: Optimized builds, code in image

**MQTT Broker**
- **EMQX 5.7 Open Source** - MQTT broker
  - Ports: 1883 (MQTT), 8883 (TLS), 8083/8084 (WebSocket)
  - Dashboard: Port 18083
  - RocksDB persistence
  - Rule engine for data routing
  - Support 100K+ concurrent connections

**Reverse Proxy**
- **Nginx 1.25+** - Reverse proxy & static file server
  - In Docker for dev
  - On host for prod
  - WebSocket proxy support
  - TLS/SSL termination

**Database Storage**
- **TimescaleDB Docker Image** - `timescale/timescaledb:latest-pg16`
  - Volume mount: `./data/timescaledb` (host persistence)
  - Estimated storage: 3.65GB/year (100 sensors @ 10min)

**Monitoring (Optional Phase 2)**
- **Prometheus 2.50+** - Metrics collection
- **Grafana 10.3+** - Visualization dashboards

---

## Development Tools

**Backend Development**
- **Poetry 1.7+** OR **uv 0.1+** - Dependency management
- **Ruff 0.2+** - Fast Python linter/formatter
- **Black 24.1+** - Code formatter
- **MyPy 1.8+** - Static type checking
- **Pytest 8.0+** - Testing framework
- **pytest-asyncio 0.23+** - Async test support

**Frontend Development**
- **pnpm 8.15+** - Package manager (fast, disk-efficient)
- **ESLint 8.56+** - Linting
- **Prettier 3.2+** - Code formatting
- **Vitest 1.2+** - Unit testing (Vite-native)
- **Playwright 1.41+** - E2E testing

**Version Control**
- **Git 2.43+**
- **Conventional Commits** - Commit message standard

**CI/CD (Future)**
- **GitHub Actions** - Automated testing & deployment

---

## Data Flow Architecture

```
Sensors (IoT Devices)
    ↓ MQTT (QoS 1)
EMQX Broker (Port 1883/8883)
    ↓ fastapi-mqtt subscription
FastAPI Backend
    ├→ TimescaleDB (persist sensor data)
    ├→ WebSocket Broadcast (real-time clients)
    └→ REST APIs (historical queries)
        ↓
React Frontend
    ├→ WebSocket (live updates)
    ├→ HTTP/REST (historical data)
    └→ Browser Notifications (alerts)
```

---

## Deployment Models

### Development Environment
```yaml
Services:
  - FastAPI (hot reload, port 8000)
  - React Dev Server (Vite HMR, port 5173)
  - TimescaleDB (port 5432)
  - EMQX (ports 1883, 8083, 18083)
  - Nginx (port 80/443, proxy to services)
  - Redis (port 6379, optional)

Volumes:
  - ./backend → /app (bind mount)
  - ./frontend → /app (bind mount)
  - ./data/timescaledb → /var/lib/postgresql/data
```

### Production Environment
```yaml
Services:
  - FastAPI (optimized image, port 8000)
  - React (static build, served by Nginx)
  - TimescaleDB (port 5432)
  - EMQX (ports 1883, 8883)
  - Nginx (port 80/443, host machine)
  - Redis (port 6379)

Volumes:
  - ./data/timescaledb → /var/lib/postgresql/data (only)
  - No code volumes (code baked into images)
```

---

## Configuration Management

**Environment Variables**
```
# Backend
DATABASE_URL=postgresql+asyncpg://user:pass@timescaledb:5432/aqms
MQTT_BROKER_HOST=emqx
MQTT_BROKER_PORT=1883
JWT_SECRET_KEY=<random-secret>
GOOGLE_CLIENT_ID=<oauth-client-id>
GOOGLE_CLIENT_SECRET=<oauth-secret>
DATA_RETENTION_DAYS=365
REDIS_URL=redis://redis:6379/0

# Frontend
VITE_API_BASE_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000/ws
VITE_GOOGLE_CLIENT_ID=<oauth-client-id>
```

**Files**
- `.env.dev` - Development environment
- `.env.prod` - Production environment
- `.env.example` - Template for new developers

---

## Security Considerations

**Authentication**
- Google OAuth 2.0 for user login
- JWT tokens (HTTP-only cookies + localStorage fallback)
- Token expiry: 24 hours
- Refresh token rotation

**MQTT Security**
- TLS/SSL on port 8883 (production)
- File-based ACL for dev
- JWT-based auth for sensors (production)
- Rate limiting per client

**Database**
- Async connection pooling (10-20 connections)
- Prepared statements (SQL injection prevention)
- Row-level security (RLS) for multi-tenancy (Phase 2)

**API Security**
- CORS configuration (whitelist origins)
- Rate limiting (100 req/min per IP)
- Input validation (Pydantic schemas)
- HTTPS only in production

**Secrets Management**
- Environment variables for secrets
- `.env` files excluded from Git (`.gitignore`)
- Docker secrets for production (optional)

---

## Performance Targets

**Backend**
- API response time: <100ms (p95)
- WebSocket latency: <50ms
- Database queries: <200ms (p99)
- Concurrent WebSocket: 100-1000 clients
- MQTT throughput: 10K msgs/sec

**Frontend**
- First Contentful Paint: <1.5s
- Time to Interactive: <3s
- Bundle size: <350KB gzipped
- Chart render: 60fps
- Virtual scrolling: 1000+ rows smooth

**Database**
- Write throughput: 1000+ rows/sec
- Query latency: <100ms (last 24h data)
- Compression ratio: 90%+ (after 7 days)
- Storage efficiency: <50GB/year (1000 sensors)

---

## Scalability Path

**Current (5-10 sensors)**
- Single FastAPI instance
- In-memory WebSocket management
- Single TimescaleDB instance
- Development-grade EMQX config

**Near-term (100 sensors)**
- Horizontal FastAPI scaling (2-3 instances)
- Redis for WebSocket pub/sub
- TimescaleDB optimization (partitioning, compression)
- Production EMQX configuration

**Long-term (1000+ sensors)**
- Load balancer (Nginx/HAProxy)
- FastAPI autoscaling (Kubernetes)
- TimescaleDB read replicas
- EMQX clustering (3+ nodes)
- CDN for static assets
- Multi-region deployment (optional)

---

## Third-Party Services (Future)

**Alerts & Notifications**
- Twilio / AWS SNS - SMS alerts (Phase 2)
- SendGrid / AWS SES - Email notifications
- Slack / Discord - Webhook integrations

**Monitoring**
- Sentry - Error tracking
- DataDog / New Relic - APM (optional)
- Uptime Robot - Availability monitoring

**Cloud Infrastructure (Optional)**
- AWS / GCP / DigitalOcean - Cloud hosting
- Cloudflare - CDN & DDoS protection

---

## Testing Strategy

**Backend Testing**
- Unit tests: Pytest (>80% coverage)
- Integration tests: Database & MQTT
- API tests: FastAPI TestClient
- Load tests: Locust (1000 concurrent WebSocket)

**Frontend Testing**
- Unit tests: Vitest + React Testing Library
- Component tests: Storybook (optional)
- E2E tests: Playwright (critical flows)
- Visual regression: Percy (optional)

**Infrastructure Testing**
- Docker Compose validation
- Health check verification
- Backup/restore procedures

---

## Documentation Standards

**Code Documentation**
- Python: Google-style docstrings
- TypeScript: TSDoc comments
- API: Auto-generated OpenAPI (FastAPI)

**Project Documentation**
- README.md - Quick start guide
- docs/system-architecture.md - Architecture diagrams
- docs/api-reference.md - API endpoints
- docs/deployment-guide.md - Deployment procedures
- docs/code-standards.md - Coding conventions

---

## Migration Path (Future Considerations)

**Kubernetes**
- Current: Docker Compose
- Future: Kubernetes (when >10 containers)
- Tools: Helm charts, Kustomize

**Message Queue**
- Current: MQTT → FastAPI → WebSocket
- Future: Apache Kafka / RabbitMQ (high throughput)

**Database Scaling**
- Current: Single TimescaleDB
- Future: Read replicas, sharding (multi-region)

**Frontend Optimization**
- Current: React SPA
- Future: Server-Side Rendering (Next.js) for SEO

---

## License & Compliance

**Open Source Libraries**
- All dependencies use MIT/Apache 2.0 licenses
- No GPL restrictions for commercial use

**Data Privacy**
- GDPR compliance (user data handling)
- Data retention policies configurable
- User data export functionality

**Air Quality Standards**
- US EPA AQI (official implementation)
- EU CAQI (reference implementation)
- WHO Guidelines (2021 edition)

---

## References & Research

Research documents location: `./docs/`

1. **TimescaleDB**: `timescaledb-best-practices.md`
2. **EMQX MQTT**: `EMQX_MQTT_Research_Report.md`
3. **FastAPI WebSocket**: `fastapi-websocket-mqtt-architecture.md`
4. **React Dashboard**: `react-dashboard-research-report.md`
5. **AQI Standards**: `aqi-standards-implementation-guide.md`
6. **Docker Setup**: `docker-multi-environment-setup.md`

---

## Unresolved Decisions

1. **Python Package Manager**: Poetry vs uv vs pip-tools
2. **Image Registry**: Docker Hub vs GitHub Container Registry
3. **Kubernetes Migration**: Timeline and trigger criteria
4. **Monitoring Stack**: Prometheus/Grafana vs third-party APM
5. **Multi-region Deployment**: Single region vs global distribution

---

## Version History

| Version | Date       | Changes                          |
|---------|------------|----------------------------------|
| 1.0     | 2026-02-16 | Initial tech stack definition    |

---

**Maintained by:** Air Quality Monitoring Team
**Next Review:** After Phase 1 implementation (estimated 3 months)
