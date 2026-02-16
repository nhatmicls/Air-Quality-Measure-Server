# Air Quality Monitoring Server

**Version:** 1.0.0
**Status:** Phase 02 - Device Registration & Authentication Complete ✅

Real-time air quality monitoring system with device registration, MQTT authentication, TimescaleDB, FastAPI, and React.

---

## 🚀 Quick Start

### Prerequisites

- Docker Desktop 4.0+ (with Docker Compose V2)
- 4GB+ RAM, 2+ CPU cores allocated to Docker
- Ports available: 80, 1883, 5173, 5432, 5433, 6379, 8000, 8083, 18083

### Setup Environment

```bash
# 1. Copy environment template
cp .env.example .env.dev

# 2. Update credentials in .env.dev
# Edit DATABASE_PASSWORD, MQTT_PASSWORD, AUTH_DB_PASSWORD, JWT_SECRET_KEY
```

### Start Development Environment

```bash
# Start all services
docker compose -f docker-compose.dev.yml up --build

# Or run in background
docker compose -f docker-compose.dev.yml up -d --build
```

### Access Services

- **Frontend Dashboard**: <http://localhost> (Nginx proxy) or <http://localhost:5173> (Direct Vite)
- **Backend API**: <http://localhost:8000/api/v1>
- **API Docs**: http://localhost:8000/docs
- **EMQX Dashboard**: http://localhost:18083 (admin/public)
- **TimescaleDB**: localhost:5432 (aqms_user / dev_password_123)
- **PostgreSQL Auth**: localhost:5433 (emqx_auth / emqx_auth_pass_123)

### Stop Services

```bash
docker compose -f docker-compose.dev.yml down

# Remove volumes (WARNING: deletes Redis/EMQX data, NOT database)
docker compose -f docker-compose.dev.yml down -v
```

---

## 📁 Project Structure

```
Air_Quality_Measure_Server/
├── backend/               # FastAPI backend
│   └── app/
│       ├── api/           # API endpoints
│       │   └── v1/
│       │       └── endpoints/
│       │           ├── device_registration.py  # Device registration
│       │           └── admin_registration.py   # Admin approval
│       ├── models/        # SQLAlchemy models
│       │   └── device_registration.py
│       ├── schemas/       # Pydantic schemas
│       ├── services/      # Business logic
│       │   └── mqtt_user_manager.py  # MQTT user provisioning
│       ├── middleware/    # Rate limiting, validation
│       ├── core/          # Config, logging
│       └── main.py        # Application entry point
├── frontend/              # React + TypeScript + Vite
│   ├── src/
│   │   ├── components/
│   │   │   └── admin/
│   │   │       └── DeviceRegistrationDashboard.tsx  # Admin UI
│   │   ├── main.tsx
│   │   └── App.tsx
│   └── vite.config.ts
├── docker/                # Docker configurations
│   ├── backend/           # FastAPI container
│   ├── frontend/          # React + Nginx container
│   ├── nginx/             # Reverse proxy
│   └── emqx/
│       ├── cluster.hocon  # EMQX auth config
│       └── README.md      # EMQX setup guide
├── scripts/               # Initialization scripts
│   ├── init-timescaledb.sh
│   └── init-emqx-auth.sh
├── database/              # All databases (local storage)
│   ├── data/              # TimescaleDB data
│   ├── auth/              # PostgreSQL auth (MQTT users/ACL)
│   ├── logs/              # Application logs (50MB max, 7-day retention)
│   └── README.md          # Backup/restore guide
├── docs/                  # Project documentation
│   ├── admin-registration-guide.md
│   ├── device-integration-guide.md
│   └── design-guidelines.md
├── research/              # Research reports & analysis
│   ├── EMQX_MQTT_Research_Report.md
│   └── DESIGN_RESEARCH_SUMMARY.md
├── docker-compose.dev.yml # Development environment
├── .env.dev               # Development variables (git-ignored)
├── .env.example           # Environment template
├── CLAUDE.md              # AI agent instructions
└── README.md              # This file
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Docker Network (app-network)                  │
│                                                                  │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐    │
│  │  Nginx   │   │ FastAPI  │   │  React   │   │  EMQX    │    │
│  │  :80     │◄─►│  :8000   │   │  :5173   │   │  :1883   │    │
│  └──────────┘   └──────────┘   └──────────┘   └──────────┘    │
│       ▲              │                              │           │
│       │              ▼                              ▼           │
│       │    ┌──────────────┐  ┌──────────┐   ┌──────────┐      │
│       │    │ TimescaleDB  │  │Postgres  │   │  Redis   │      │
│       │    │   :5432      │  │Auth:5433 │   │  :6379   │      │
│       │    └──────────────┘  └──────────┘   └──────────┘      │
│       │         │                  │                            │
│       │         └──────────────────┴──── ./database/ (local)   │
│       └────────────────────── Client Requests ─────────────────┘
│
└─────────────────────────────────────────────────────────────────┘
```

**Key Features:**

- **Databases**: All data stored in `./database/` folder (local machine)
  - `./database/data/` - TimescaleDB (67MB) - Air quality sensor readings
  - `./database/auth/` - PostgreSQL (47MB) - EMQX authentication & ACL
- **Hot Reload**: Backend & frontend auto-reload on code changes
- **Health Checks**: All services monitored
- **Reverse Proxy**: Nginx handles routing & WebSocket upgrades
- **API Versioning**: All endpoints prefixed with `/api/v1/`

---

## 🎨 Design System

**Primary Reference:** `docs/aqi-design-guidelines/`

- **Design Language:** Industrial Angular
- **Typography:** Space Grotesk + Roboto Mono
- **Colors:** EPA AQI 6-tier scale + Dark/Light themes
- **Spacing:** 4px base grid system
- **CRITICAL:** Zero border-radius, rectangular aesthetic

See [Design Guidelines](docs/aqi-design-guidelines/README.md) for complete specifications.

---

## 🛠️ Development

### Backend Development

```bash
# Backend runs in Docker with hot reload
# Edit files in ./backend/app/ - changes auto-reload

# View logs
docker logs -f aqms-backend-dev

# Access container shell
docker exec -it aqms-backend-dev /bin/bash

# Run tests (when implemented)
docker exec -it aqms-backend-dev pytest
```

### Frontend Development

```bash
# Frontend runs Vite dev server with HMR
# Edit files in ./frontend/src/ - instant hot module replacement

# View logs
docker logs -f aqms-frontend-dev

# Access container shell
docker exec -it aqms-frontend-dev /bin/sh

# Install new npm package
docker exec -it aqms-frontend-dev npm install <package>
```

### Database Management

```bash
# Access PostgreSQL CLI
docker exec -it aqms-timescaledb-dev psql -U aqms_user -d air_quality

# Verify TimescaleDB extension
docker exec -it aqms-timescaledb-dev psql -U aqms_user -d air_quality -c "SELECT timescaledb_version();"

# Backup database (stored in ./database/)
# Database folder is already on local machine - just copy ./database/

# Restore database
# Stop containers, replace ./database/ contents, restart
```

### MQTT Testing

```bash
# Access EMQX dashboard
open http://localhost:18083
# Default credentials: admin / public

# Publish test message (requires mosquitto_pub)
mosquitto_pub -h localhost -p 1883 -t "sensors/test/co2" -m '{"value": 580, "unit": "ppm"}'

# Subscribe to topic
mosquitto_sub -h localhost -p 1883 -t "sensors/#" -v
```

---

## 📋 Implementation Status

### ✅ Phase 01: Infrastructure & Docker Setup (COMPLETED)

- [x] Project directory structure
- [x] Backend Dockerfile (multi-stage: dev + prod)
- [x] Frontend Dockerfile (multi-stage: dev + nginx-prod)
- [x] Docker Compose development environment
- [x] TimescaleDB initialization script
- [x] EMQX MQTT broker configuration with PostgreSQL auth
- [x] Nginx reverse proxy
- [x] Environment variables (.env.dev + .env.example)
- [x] Database storage in local `./database/` folder
- [x] Logging system (50MB max, 7-day retention)

### ✅ Phase 02: Device Registration & Authentication (COMPLETED)

- [x] Device registration endpoint (`POST /api/v1/sensors/register`)
- [x] Device ID validation (96-bit hex, lowercase support)
- [x] Duplicate registration prevention
- [x] Admin approval dashboard (React TypeScript)
- [x] Device approval/rejection workflows
- [x] MQTT user provisioning (direct PostgreSQL access)
- [x] ACL rule management for device topics
- [x] PostgreSQL ENUM for registration status
- [x] Rate limiting (2 requests/minute)
- [x] Dark theme support for admin dashboard

### 🚧 Phase 03: Sensor Data Processing (NEXT)

- [ ] Create hypertables for sensor readings
- [ ] Define SQLAlchemy models for sensor data
- [ ] Create continuous aggregates
- [ ] Set up data retention policies
- [ ] Implement compression
- [ ] Real-time data validation
- [ ] WebSocket updates for live data

### 🔜 Future Phases

- [ ] AQI calculation engine
- [ ] Historical data analysis
- [ ] Alert & notification system
- [ ] User authentication & authorization
- [ ] Public API with rate limiting
- [ ] Mobile app integration

---

## 🔍 Troubleshooting

### Services won't start

```bash
# Check Docker resources (needs 4GB RAM minimum)
docker system info

# Check port conflicts
netstat -an | grep -E "80|1883|5432|8000|5173"

# View service logs
docker compose -f docker-compose.dev.yml logs <service-name>
```

### Database connection errors

```bash
# Verify TimescaleDB is healthy
docker ps | grep timescaledb

# Check database logs
docker logs aqms-timescaledb-dev

# Ensure ./database/ folder has correct permissions
ls -la database/
```

### Hot reload not working

```bash
# For backend: Check bind mount
docker inspect aqms-backend-dev | grep -A 10 Mounts

# For frontend: Vite uses polling in Docker
# Already configured in vite.config.ts (usePolling: true)
```

---

## 📚 Documentation

- [Design Guidelines](docs/aqi-design-guidelines/README.md) - UI/UX design system
- [Tech Stack](docs/tech-stack.md) - Technology decisions
- [Implementation Plan](plans/260216-1400-air-quality-monitoring-bootstrap/plan.md) - Complete roadmap
- [CLAUDE.md](CLAUDE.md) - AI agent instructions

---

## 🤝 Contributing

This project follows the implementation plan in `plans/260216-1400-air-quality-monitoring-bootstrap/`.

Development workflow:
1. Read phase documentation before starting work
2. Follow design guidelines in `docs/aqi-design-guidelines/`
3. Update phase status as you progress
4. Document deviations in phase files

---

## 📄 License

MIT License - See [LICENSE](LICENSE) file

---

**Current Phase:** 02 - Device Registration & Authentication ✅
**Next Phase:** 03 - Sensor Data Processing
**Last Updated:** 2026-02-16
