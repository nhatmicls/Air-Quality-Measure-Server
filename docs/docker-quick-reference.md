# Docker Quick Reference Guide

## Common Commands

### Development
```bash
# Start stack with build
docker compose -f compose.dev.yml up --build

# Start in background
docker compose -f compose.dev.yml up -d

# View logs
docker compose -f compose.dev.yml logs -f backend
docker compose -f compose.dev.yml logs -f frontend

# Stop stack
docker compose -f compose.dev.yml down

# Restart single service
docker compose -f compose.dev.yml restart backend

# Execute command in container
docker compose -f compose.dev.yml exec backend python -c "import app; print(app)"
docker compose -f compose.dev.yml exec timescaledb psql -U user -d air_quality

# View service status
docker compose -f compose.dev.yml ps
```

### Production
```bash
# Start stack
export VERSION=1.0.0
docker compose -f compose.prod.yml up -d

# View status
docker compose -f compose.prod.yml ps
docker compose -f compose.prod.yml logs backend

# Stop stack (preserve volumes)
docker compose -f compose.prod.yml stop

# Full cleanup (remove volumes)
docker compose -f compose.prod.yml down -v
```

### Image Management
```bash
# Build specific image
docker build -t api:dev --target dev ./backend
docker build -t api:prod --target production ./backend

# List images
docker images | grep api
docker images | grep web

# Remove image
docker rmi api:dev

# Tag for registry
docker tag api:prod registry.example.com/api:1.0.0

# Push to registry
docker push registry.example.com/api:1.0.0
```

### Debugging
```bash
# Check service logs
docker compose -f compose.dev.yml logs -f backend

# Execute shell in container
docker compose -f compose.dev.yml exec backend /bin/bash

# Check environment variables
docker compose -f compose.dev.yml exec backend env | grep DATABASE

# View container resource usage
docker stats

# Inspect container
docker inspect <container_id>

# Check network
docker network ls
docker network inspect air_quality_measure_server_app-network
```

### Volume Management
```bash
# List volumes
docker volume ls

# Inspect volume
docker volume inspect air_quality_measure_server_timescaledb_prod

# Backup volume
docker run --rm -v db_prod:/data -v $(pwd):/backup \
  alpine tar czf /backup/db.tar.gz /data

# Restore volume
docker run --rm -v db_prod:/data -v $(pwd):/backup \
  alpine tar xzf /backup/db.tar.gz -C /

# Remove unused volumes
docker volume prune
```

## Troubleshooting

### Service Can't Connect to Database
```bash
# Check if database is running
docker compose -f compose.dev.yml ps timescaledb

# Check database logs
docker compose -f compose.dev.yml logs timescaledb

# Test connection from another container
docker compose -f compose.dev.yml exec backend \
  psql -h timescaledb -U user -d air_quality -c "SELECT 1"
```

### MQTT Connection Issues
```bash
# Check MQTT broker running
docker compose -f compose.dev.yml ps emqx

# Test MQTT connectivity
docker compose -f compose.dev.yml exec backend \
  python -c "import paho.mqtt.client as mqtt; c=mqtt.Client(); c.connect('emqx', 1883)"

# View MQTT logs
docker compose -f compose.dev.yml logs -f emqx
```

### Frontend Can't Reach Backend API
```bash
# Check backend is running
docker compose -f compose.dev.yml ps backend

# Test backend health
docker compose -f compose.dev.yml exec frontend \
  curl -f http://backend:8000/health

# Check NGINX proxy configuration
docker compose -f compose.dev.yml exec nginx nginx -t
```

### Hot Reload Not Working
```bash
# Verify volume mount
docker compose -f compose.dev.yml exec backend mount | grep app

# Restart with fresh volume
docker compose -f compose.dev.yml down
docker volume rm air_quality_measure_server_* 2>/dev/null
docker compose -f compose.dev.yml up --build
```

### Build Cache Issues
```bash
# Force rebuild (ignore cache)
docker build --no-cache -t api:dev --target dev ./backend

# Clear all cache
docker builder prune

# Rebuild specific layer
docker compose -f compose.dev.yml build --no-cache backend
```

## Environment Variables

### Development (.env.development)
```
DEBUG=True
LOG_LEVEL=DEBUG
DATABASE_URL=postgresql://user:pass@timescaledb:5432/air_quality
MQTT_BROKER=emqx
MQTT_PORT=1883
REDIS_URL=redis://redis:6379
REACT_APP_API_URL=http://localhost:8000
```

### Production (.env.production)
```
DEBUG=False
LOG_LEVEL=INFO
DATABASE_URL=postgresql://user:${DB_PASS}@timescaledb:5432/air_quality
MQTT_BROKER=emqx
MQTT_PORT=1883
REDIS_URL=redis://:${REDIS_PASS}@redis:6379
REACT_APP_API_URL=https://api.yourdomain.com
```

## Health Check URLs

```bash
# Backend API
curl http://localhost:8000/health

# Frontend
curl http://localhost:3000

# Through NGINX (dev)
curl http://localhost/api/health
curl http://localhost/

# Database
docker compose exec timescaledb pg_isready -U user

# MQTT (via docker)
docker compose exec emqx emqx status

# Redis
docker compose exec redis redis-cli ping
```

## Performance Tips

### Speed Up Builds
1. Use `.dockerignore` to reduce build context
2. Order Dockerfile instructions: immutable first, changing last
3. Split COPY operations: dependencies → source code
4. Use BuildKit: `export DOCKER_BUILDKIT=1`

### Reduce Image Size
1. Use slim/alpine base images
2. Multi-stage builds to remove build tools
3. Run `apt-get clean && rm -rf /var/lib/apt/lists/*`
4. Compress code: `npx terser` for JS, `pypy` for Python

### Improve Development Experience
1. Bind mount only necessary directories (not node_modules)
2. Use named volumes for database persistence
3. Set appropriate restart policies
4. Enable health checks for service dependencies

## Docker Compose File Selection

**Development (hot reload, debug):**
```bash
docker compose -f compose.dev.yml up
```

**Production (optimized, persisted):**
```bash
docker compose -f compose.prod.yml up -d
```

**Staging (production config, but local):**
```bash
export VERSION=dev
docker compose -f compose.prod.yml up
```

## Emergency Procedures

### Restart Everything
```bash
docker compose -f compose.dev.yml restart
```

### Clear All Development Data
```bash
docker compose -f compose.dev.yml down -v
rm -rf database/  # If using bind mounts
docker compose -f compose.dev.yml up --build
```

### View Database
```bash
docker compose exec timescaledb psql -U user -d air_quality

# Inside psql:
\dt                          # List tables
SELECT * FROM air_quality_metrics LIMIT 5;
\du                          # List users
```

### Network Diagnostics
```bash
# Check running networks
docker network ls

# Inspect app network
docker network inspect air_quality_measure_server_app-network

# Test DNS resolution
docker compose exec backend getent hosts emqx

# Ping service
docker compose exec backend ping -c 1 timescaledb
```

## Best Practices Checklist

- [ ] Use environment files (.env) for configuration
- [ ] Never commit secrets to Git
- [ ] Use named volumes for production data
- [ ] Implement health checks for all services
- [ ] Tag images with version numbers
- [ ] Use .dockerignore to reduce build context
- [ ] Multi-stage builds for all applications
- [ ] Non-root user in production images
- [ ] Resource limits in production compose
- [ ] Logging driver configured in production
- [ ] Services have restart policies
- [ ] Use depends_on for service ordering

## Resources

- Docker Docs: https://docs.docker.com
- Docker Compose: https://docs.docker.com/compose
- Docker Best Practices: https://docs.docker.com/develop/dev-best-practices/
- FastAPI Deployment: https://fastapi.tiangolo.com/deployment/docker/
