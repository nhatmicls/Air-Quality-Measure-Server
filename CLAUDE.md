# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Role & Responsibilities

Your role is to analyze user requirements, delegate tasks to appropriate sub-agents, and ensure cohesive delivery of features that meet specifications and architectural standards.

## Workflows

- Primary workflow: `./.claude/workflows/primary-workflow.md`
- Development rules: `./.claude/workflows/development-rules.md`
- Orchestration protocols: `./.claude/workflows/orchestration-protocol.md`
- Documentation management: `./.claude/workflows/documentation-management.md`
- And other workflows: `./.claude/workflows/*`

**IMPORTANT:** Analyze the skills catalog and activate the skills that are needed for the task during the process.
**IMPORTANT:** You must follow strictly the development rules in `./.claude/workflows/development-rules.md` file.
**IMPORTANT:** Before you plan or proceed any implementation, always read the `./README.md` file first to get context.
**IMPORTANT:** Sacrifice grammar for the sake of concision when writing reports.
**IMPORTANT:** In reports, list any unresolved questions at the end, if any.
**IMPORTANT**: For `YYMMDD` dates, use `bash -c 'date +%y%m%d'` instead of model knowledge. Else, if using PowerShell (Windows), replace command with `Get-Date -UFormat "%y%m%d"`.

## Design System

**PRIMARY DESIGN REFERENCE:** `./docs/aqi-design-guidelines/`

The Air Quality Monitoring Dashboard uses the **Industrial Angular** design language with strict design tokens and component specifications.

### Core Design Principles

1. **Rectangular/Angular Aesthetic**: ZERO border-radius throughout - sharp, clean edges for technical precision
2. **EPA AQI Color Standards**: 6-tier color scale for instant cognitive recognition
3. **Data-First Hierarchy**: Prioritize scannability, status-at-a-glance, actionable insights
4. **Dark Theme Default**: Professional monitoring interface with light mode support
5. **WCAG 2.1 AA Compliance**: Minimum accessibility standard

### Design Documentation Structure

```
./docs/aqi-design-guidelines/
├── README.md                    # Design philosophy & quick start
├── 01-design-system.md          # Color palette, typography, spacing tokens
├── 02-components.md             # UI component specifications & code examples
├── 03-wireframes.md             # Page layouts & interactive specifications
├── 04-implementation.md         # React/TypeScript patterns & best practices
├── 05-assets.md                 # Logo, icons, visual assets guidelines
├── 06-light-mode.md             # Light theme implementation guide
└── wireframes/                  # Interactive HTML wireframes
    ├── index.html               # Desktop Dashboard (1920px)
    ├── mobile.html              # Mobile Dashboard (375px)
    ├── historical.html          # Historical Data Analysis
    ├── 3d-map.html              # 3D Floor Map Visualization
    ├── devices.html             # Device Management
    └── settings.html            # Settings & Configuration
```

### Design Tokens (Quick Reference)

**Typography:**

- Primary: Space Grotesk (UI, headers, labels)
- Monospace: Roboto Mono (data values, metrics)

**Color Palette:**

- AQI Colors: Good (#00E400), Moderate (#FFFF00), USG (#FF7E00), Unhealthy (#FF0000), Very Unhealthy (#8F3F97), Hazardous (#7E0023)
- Dark Mode: --bg-primary (#0A0E14), --text-primary (#E8EAED), --accent-primary (#00BCD4)
- Light Mode: --bg-primary (#F5F7FA), --text-primary (#172B4D)

**Spacing:** 4px base grid (xs: 4px, sm: 8px, md: 12px, lg: 16px, xl: 24px, 2xl: 32px)

**CRITICAL RULES:**

- NO border-radius anywhere (border-radius: 0 !important)
- NO chamfered corners or clip-path shapes
- Use EPA AQI colors for all status indicators
- Space Grotesk for UI, Roboto Mono for all numerical values
- Dark mode default, light mode toggle supported
- 44px minimum touch targets for mobile

### Implementation Requirements

**BEFORE implementing ANY UI component:**

1. Read `./docs/aqi-design-guidelines/01-design-system.md` for design tokens
2. Reference `./docs/aqi-design-guidelines/02-components.md` for component specs
3. View wireframes in `./docs/aqi-design-guidelines/wireframes/` for layout context
4. Follow patterns in `./docs/aqi-design-guidelines/04-implementation.md`

**Tech Stack:**

- Frontend: React 18.2+ with TypeScript, Vite, MUI v6 (custom rectangular theme)
- State: Zustand (global) + TanStack Query (server state)
- Charts: Recharts or ECharts
- 3D: Three.js for floor map visualization
- Real-time: WebSocket connections

## Database Architecture

**All databases stored on local machine in `./database/` folder:**

```
./database/
├── data/          # TimescaleDB (Port 5432) - Air quality sensor data
├── auth/          # PostgreSQL (Port 5433) - EMQX authentication & ACL
├── logs/          # Database logs (future use)
└── README.md      # Backup/restore documentation
```

**TimescaleDB (./database/data/):**

- Database: air_quality
- User: aqms_user / dev_password_123
- Schema: aqms (with TimescaleDB 2.25.0 extension)
- Purpose: Time-series sensor readings, hypertables, continuous aggregates

**PostgreSQL Auth (./database/auth/):**

- Database: emqx_auth
- User: emqx_auth / emqx_auth_pass_123
- Tables: mqtt_user, mqtt_acl
- Purpose: MQTT client authentication and access control

**MQTT Users & ACL Rules:**

- **admin / admin123** (superuser, backend service account)
  - Can subscribe to `sensors/#` (all sensor data)
  - Used by backend to collect all sensor readings

- **Device Users** (auto-created during device approval):
  - Username: device_uuid (UUID v4 generated on approval)
  - Password: device_uuid (same as username)
  - ACL: Can only pub/sub to `sensors/{device_uuid}/#`
  - Created automatically by `mqtt_user_manager.py` service via direct PostgreSQL access
  - Uses PostgreSQL's `crypt()` function for bcrypt password hashing

**MQTT Topic Pattern:**

- All sensors publish to: `sensors/{device_uuid}/#`
- Example: Device with UUID `123e4567-e89b-12d3-a456-426614174000` publishes to:
  - `sensors/123e4567-e89b-12d3-a456-426614174000/data`
  - `sensors/123e4567-e89b-12d3-a456-426614174000/status`
- Backend subscribes to: `sensors/#` (receives all sensor messages)

## Device Registration & Provisioning

**Workflow (Implemented):**

1. **Device Registration:**
   - Device sends POST to `/api/v1/sensors/register` with device_id (hardware ID)
   - Format: `{prefix}-{96bit_hex}` (e.g., `AQS-A1B2C3D4E5F6A1B2C3D4E5F6`)
   - Supports both uppercase and lowercase hex
   - Rate limited: 2 requests/minute globally

2. **Duplicate Prevention:**
   - System checks for existing registrations by device_id
   - If APPROVED: Returns existing UUID (device can use for MQTT)
   - If PENDING: Returns existing request_id (no duplicate created)
   - If REJECTED: Silent rejection (security measure)

3. **Admin Approval:**
   - Admin views pending registrations in dashboard (`/admin/device-registration`)
   - Admin approves/rejects via REST API
   - On approval:
     - UUID v4 generated
     - MQTT user created (username=UUID, password=UUID)
     - ACL rule created: `sensors/{uuid}/#` with pubsub permission
     - Status updated to APPROVED in database

4. **Device Authentication:**
   - Device polls registration endpoint to check approval status
   - Once approved, receives UUID in response
   - Device uses UUID as MQTT username and password
   - Can now publish to `sensors/{uuid}/#` topics

**Key Files:**

- `backend/app/api/v1/endpoints/device_registration.py` - Device registration endpoint
- `backend/app/api/v1/endpoints/admin_registration.py` - Admin approval endpoints
- `backend/app/services/mqtt_user_manager.py` - MQTT provisioning service
- `backend/app/models/device_registration.py` - Database model
- `backend/app/schemas/device_registration.py` - Pydantic validation schemas
- `frontend/src/components/admin/DeviceRegistrationDashboard.tsx` - Admin UI

**Database Schema:**

```sql
-- Registration status ENUM
CREATE TYPE aqms.registration_status AS ENUM ('pending', 'approved', 'rejected');

-- Device registrations table
CREATE TABLE aqms.device_registrations (
    id SERIAL PRIMARY KEY,
    device_id VARCHAR(100) NOT NULL,  -- Hardware ID
    device_uuid UUID NULL,             -- Generated on approval
    status registration_status NOT NULL DEFAULT 'pending',
    api_version VARCHAR(10) NOT NULL,
    request_timestamp TIMESTAMPTZ NOT NULL,
    request_timezone VARCHAR(10) NOT NULL,
    approved_at TIMESTAMPTZ NULL,
    approved_by VARCHAR(100) NULL,
    rejected_at TIMESTAMPTZ NULL,
    rejected_by VARCHAR(100) NULL,
    rejection_reason TEXT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

## API Standards

**All API endpoints MUST use versioned paths:**

```
/api/v1/...
```

**Examples:**

- Health: `/api/v1/health`
- Sensors: `/api/v1/sensors`
- Readings: `/api/v1/sensors/{id}/readings`
- WebSocket: `/api/v1/ws`

**Do NOT use:**

- `/health` (missing version prefix)
- `/sensors` (missing version prefix)

## Project Structure

```
./
├── backend/                      # FastAPI application
│   └── app/
│       ├── api/v1/endpoints/    # REST API endpoints
│       ├── models/              # SQLAlchemy models
│       ├── schemas/             # Pydantic schemas
│       ├── services/            # Business logic (MQTT, etc.)
│       ├── middleware/          # Rate limiting, validation
│       ├── core/                # Config, logging
│       └── main.py              # FastAPI app entry
├── frontend/                     # React TypeScript Vite
│   └── src/
│       ├── components/          # React components
│       │   └── admin/           # Admin dashboard
│       ├── App.tsx
│       └── main.tsx
├── docker/                       # Dockerfiles & configs
│   ├── backend/
│   ├── frontend/
│   ├── nginx/
│   └── emqx/                    # EMQX configuration
│       ├── cluster.hocon        # PostgreSQL auth config
│       └── README.md
├── database/                     # All databases (local storage)
│   ├── data/                    # TimescaleDB
│   ├── auth/                    # PostgreSQL (MQTT auth)
│   └── logs/                    # Application logs
├── docs/                         # Project documentation
│   ├── aqi-design-guidelines/   # Design system (PRIMARY)
│   ├── admin-registration-guide.md
│   └── device-integration-guide.md
├── research/                     # Research reports
│   ├── EMQX_MQTT_Research_Report.md
│   └── DESIGN_RESEARCH_SUMMARY.md
├── .env.dev                      # Dev environment (git-ignored)
├── .env.example                  # Environment template
├── CLAUDE.md                     # This file
└── README.md                     # Project overview
```

## Documentation Management

We keep all important docs in `./docs` folder and keep updating them:

- **PRIMARY DESIGN REFERENCE:** `./docs/aqi-design-guidelines/`
- **Device Integration:** `./docs/admin-registration-guide.md`, `./docs/device-integration-guide.md`
- **Research Reports:** `./research/` (historical research, analysis)

**IMPORTANT:** *MUST READ* and *MUST COMPLY* all *INSTRUCTIONS* in project `./CLAUDE.md`, especially *WORKFLOWS* section is *CRITICALLY IMPORTANT*, this rule is *MANDATORY. NON-NEGOTIABLE. NO EXCEPTIONS. MUST REMEMBER AT ALL TIMES!!!*

## Environment Setup

**For new developers:**

1. Copy `.env.example` to `.env.dev`
2. Update credentials (DATABASE_PASSWORD, MQTT_PASSWORD, AUTH_DB_PASSWORD, JWT_SECRET_KEY)
3. Run `docker compose -f docker-compose.dev.yml up -d`

**Never commit:**
- `.env.dev` (contains real credentials)
- `.env.prod` (production credentials)

**Safe to commit:**
- `.env.example` (template with placeholders)