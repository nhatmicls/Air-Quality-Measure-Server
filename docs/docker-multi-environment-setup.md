# Docker Multi-Environment Setup for Air Quality Monitoring System

## 1. Multi-Stage Dockerfile: FastAPI (Dev/Prod)

```dockerfile
# Stage 1: Builder
FROM python:3.11-slim as builder

WORKDIR /build
RUN apt-get update && apt-get install -y --no-install-recommends gcc libpq-dev && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Stage 2: Development (optional, for docker compose dev)
FROM python:3.11-slim as dev

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libpq5 && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

COPY . .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--reload"]

# Stage 3: Production
FROM python:3.11-slim as production

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libpq5 && \
    groupadd -r appuser && useradd -r -g appuser appuser && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH PYTHONUNBUFFERED=1

COPY . .
RUN chown -R appuser:appuser /app
USER appuser

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["gunicorn", "main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", \
     "--bind", "0.0.0.0:8000"]
```

**Build commands:**
```bash
# Development
docker build --target dev -t api:dev .

# Production
docker build --target production -t api:prod .
```

## 2. Multi-Stage Dockerfile: React (Dev/Prod)

```dockerfile
# Stage 1: Builder
FROM node:18-alpine as builder

WORKDIR /build
COPY package*.json .
RUN npm ci --only=production && \
    cp -r node_modules /prod_node_modules

RUN npm ci  # Full install with dev deps

COPY . .
RUN npm run build

# Stage 2: Development
FROM node:18-alpine as dev

WORKDIR /app
COPY package*.json .
RUN npm install

EXPOSE 3000
CMD ["npm", "start"]

# Stage 3: Production
FROM node:18-alpine as production

WORKDIR /app
RUN apk add --no-cache curl

COPY --from=builder /build/build ./build
COPY --from=builder /prod_node_modules ./node_modules
COPY package.json .

EXPOSE 3000
HEALTHCHECK --interval=30s CMD curl -f http://localhost:3000 || exit 1

CMD ["npx", "serve", "-s", "build", "-l", "3000"]
```

**Note:** For production, use NGINX instead:
```dockerfile
FROM nginx:alpine as production
COPY --from=builder /build/build /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
```

## 3. Docker Compose: Development Environment

```yaml
# compose.dev.yml (override)
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      target: dev
    ports:
      - "8000:8000"
    volumes:
      - ./backend:/app
      - /app/__pycache__
    environment:
      - DEBUG=True
      - DATABASE_URL=postgresql://user:pass@timescaledb:5432/air_quality
      - MQTT_BROKER=emqx
      - REDIS_URL=redis://redis:6379
    depends_on:
      - timescaledb
      - emqx
      - redis
    networks:
      - app-network

  frontend:
    build:
      context: ./frontend
      target: dev
    ports:
      - "3000:3000"
    volumes:
      - ./frontend/src:/app/src
    environment:
      - REACT_APP_API_URL=http://localhost:8000
    depends_on:
      - backend
    networks:
      - app-network

  timescaledb:
    image: timescale/timescaledb:latest-pg15
    ports:
      - "5432:5432"
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
      POSTGRES_DB: air_quality
    volumes:
      - timescaledb_dev:/var/lib/postgresql/data
    networks:
      - app-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U user"]
      interval: 10s
      timeout: 5s
      retries: 5

  emqx:
    image: emqx/emqx:latest
    ports:
      - "1883:1883"
      - "8083:8083"
    environment:
      EMQX_LISTENER_TCP_DEFAULT_BIND: "0.0.0.0:1883"
    networks:
      - app-network

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    networks:
      - app-network

volumes:
  timescaledb_dev:

networks:
  app-network:
    driver: bridge
```

**Usage:**
```bash
docker compose -f compose.dev.yml up --build
```

## 4. Docker Compose: Production Environment

```yaml
# compose.prod.yml
version: '3.8'

services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.prod.conf:/etc/nginx/nginx.conf:ro
      - ./certs:/etc/nginx/certs:ro
    depends_on:
      - backend
      - frontend
    networks:
      - app-network
    restart: always

  backend:
    image: ${REGISTRY}/api:${VERSION}
    restart: always
    environment:
      - DEBUG=False
      - DATABASE_URL=postgresql://user:${DB_PASS}@timescaledb:5432/air_quality
      - MQTT_BROKER=emqx
      - REDIS_URL=redis://redis:6379
    deploy:
      resources:
        limits:
          cpus: '1'
          memory: 1G
        reservations:
          cpus: '0.5'
          memory: 512M
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    depends_on:
      - timescaledb
      - emqx
      - redis
    networks:
      - app-network
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  frontend:
    image: ${REGISTRY}/web:${VERSION}
    restart: always
    environment:
      - REACT_APP_API_URL=https://api.yourdomain.com
    deploy:
      resources:
        limits:
          cpus: '0.5'
          memory: 512M
    networks:
      - app-network

  timescaledb:
    image: timescale/timescaledb:latest-pg15
    restart: always
    environment:
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASS}
      POSTGRES_DB: air_quality
    volumes:
      - timescaledb_prod:/var/lib/postgresql/data
    networks:
      - app-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER}"]
      interval: 30s
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "5"

  emqx:
    image: emqx/emqx:latest
    restart: always
    environment:
      EMQX_LISTENER_TCP_DEFAULT_BIND: "0.0.0.0:1883"
    volumes:
      - emqx_data:/opt/emqx/data
    networks:
      - app-network
    deploy:
      resources:
        limits:
          cpus: '0.5'
          memory: 512M

  redis:
    image: redis:7-alpine
    restart: always
    command: redis-server --requirepass ${REDIS_PASS}
    volumes:
      - redis_prod:/data
    networks:
      - app-network
    deploy:
      resources:
        limits:
          cpus: '0.25'
          memory: 256M

volumes:
  timescaledb_prod:
  emqx_data:
  redis_prod:

networks:
  app-network:
    driver: bridge
```

**Usage:**
```bash
docker compose -f compose.prod.yml up -d
```

## 5. Environment Files

**.env.development**
```bash
DEBUG=True
DATABASE_URL=postgresql://user:pass@timescaledb:5432/air_quality
MQTT_BROKER=emqx
MQTT_PORT=1883
REDIS_URL=redis://redis:6379
REACT_APP_API_URL=http://localhost:8000
LOG_LEVEL=DEBUG
```

**.env.production**
```bash
DEBUG=False
DATABASE_URL=postgresql://${DB_USER}:${DB_PASS}@timescaledb:5432/air_quality
MQTT_BROKER=emqx.internal
MQTT_PORT=1883
REDIS_URL=redis://:${REDIS_PASS}@redis:6379
REACT_APP_API_URL=https://api.yourdomain.com
LOG_LEVEL=INFO
```

## 6. Volume Management

**Development:** Bind mounts for code + named volume for DB
```yaml
volumes:
  - ./backend:/app          # Code hot-reload
  - db_dev:/var/lib/postgresql/data
```

**Production:** Only named volumes (faster, safer)
```yaml
volumes:
  - db_prod:/var/lib/postgresql/data
  - emqx_data:/opt/emqx/data
```

**Commands:**
```bash
# Backup volume
docker run --rm -v db_prod:/data -v $(pwd):/backup \
  alpine tar czf /backup/db.tar.gz /data

# Restore volume
docker run --rm -v db_prod:/data -v $(pwd):/backup \
  alpine tar xzf /backup/db.tar.gz -C /
```

## 7. NGINX Configuration

**Development (localhost):**
```nginx
upstream backend {
    server backend:8000;
}

upstream frontend {
    server frontend:3000;
}

server {
    listen 80;
    server_name localhost;

    location /api/ {
        proxy_pass http://backend/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    location / {
        proxy_pass http://frontend;
    }
}
```

**Production (HTTPS):**
```nginx
upstream backend {
    server backend:8000;
}

server {
    listen 443 ssl http2;
    server_name api.yourdomain.com;

    ssl_certificate /etc/nginx/certs/cert.pem;
    ssl_certificate_key /etc/nginx/certs/key.pem;

    location /api/ {
        proxy_pass http://backend/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_buffering off;
    }
}

server {
    listen 80;
    server_name api.yourdomain.com;
    return 301 https://$server_name$request_uri;
}
```

## 8. Build & Deployment Workflow

**Development:**
```bash
# Initial setup
docker compose -f compose.dev.yml build
docker compose -f compose.dev.yml up

# View logs
docker compose -f compose.dev.yml logs -f backend
```

**Production:**
```bash
# Build & push images
docker build -t ${REGISTRY}/api:${VERSION} --target production ./backend
docker build -t ${REGISTRY}/web:${VERSION} --target production ./frontend
docker push ${REGISTRY}/api:${VERSION}
docker push ${REGISTRY}/web:${VERSION}

# Deploy
docker compose -f compose.prod.yml pull
docker compose -f compose.prod.yml up -d

# Verify health
docker compose -f compose.prod.yml ps
```

## 9. .dockerignore Template

```
# Development
node_modules
npm-debug.log
__pycache__
*.pyc
.pytest_cache

# VCS
.git
.gitignore
.github

# IDE
.vscode
.idea
*.swp
*.swo

# Build artifacts
build
dist
.next
coverage

# OS
.DS_Store
Thumbs.db

# Environment
.env.local
.env.*.local

# Documentation (optional)
docs
README.md
```

## 10. Network & Service Discovery

Docker Compose auto-configures DNS. Services reach each other by name:

```python
# FastAPI
import asyncio
import paho.mqtt.client as mqtt

# Service discovery via DNS
mqtt_client = mqtt.Client()
mqtt_client.connect('emqx', 1883)  # Service name resolves automatically

# Database connection
DATABASE_URL = "postgresql://user:pass@timescaledb:5432/air_quality"
```

**Custom network aliases:**
```yaml
services:
  backend:
    networks:
      app-network:
        aliases:
          - api
          - api-service
```

## Best Practices Summary

| Aspect | Dev | Prod |
|--------|-----|------|
| **Images** | Source build | Pre-built, versioned |
| **Volumes** | Bind mounts + named | Named only |
| **Restart** | No | Always |
| **Resources** | Unlimited | Limited (cpu, memory) |
| **Logging** | Console | JSON file (rotated) |
| **Health checks** | Optional | Required |
| **Environment** | DEBUG=True | DEBUG=False |
| **Code location** | Host (mounted) | Inside image |
| **Networking** | NGINX optional | NGINX required |

## Deployment Command Reference

```bash
# Development
docker compose -f compose.dev.yml up --build

# Production
export VERSION=1.0.0 REGISTRY=your.registry.com
docker compose -f compose.prod.yml -f compose.prod.yml up -d --remove-orphans

# Clean up
docker compose -f compose.prod.yml down -v  # Remove volumes too
docker system prune -a                       # Remove unused images/volumes
```

---

**Sources & References:**
- [Docker Multi-Stage Builds](https://docs.docker.com/build/building/multi-stage/)
- [Docker Compose Production Guide](https://docs.docker.com/compose/production/)
- [FastAPI Docker Deployment](https://fastapi.tiangolo.com/deployment/docker/)
- [React Docker Multi-Stage Builds](https://www.docker.com/blog/how-to-dockerize-react-app/)
- [Docker Volume Persistence](https://docs.docker.com/engine/storage/volumes/)
- [NGINX Reverse Proxy](https://docs.docker.com/compose/how-tos/networking/)
- [Docker Build Cache Optimization](https://docs.docker.com/build/cache/optimize/)
