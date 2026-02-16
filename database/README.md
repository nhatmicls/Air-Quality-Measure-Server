# Database Storage Structure

This folder contains all database data stored on the local machine.

## Directory Structure

```
database/
├── data/          # TimescaleDB (Air Quality Data)
│                  # Port: 5432
│                  # Database: air_quality
│                  # User: aqms_user
│
├── auth/          # PostgreSQL (EMQX Authentication)
│                  # Port: 5433
│                  # Database: emqx_auth
│                  # User: emqx_auth
│
└── logs/          # Database logs (future use)
```

## Important Notes

- **DO NOT DELETE** these folders while containers are running
- Data is persisted across container restarts
- To reset databases, stop containers first: `docker compose -f docker-compose.dev.yml down`
- Then delete the contents of `data/` or `auth/` folders as needed
- Restart containers to trigger fresh initialization

## Database Sizes

Check folder sizes with:
```bash
du -sh database/*/
```

## Backup

To backup databases, simply copy these folders:
```bash
# Backup all databases
cp -r database/ database-backup-$(date +%Y%m%d)/

# Backup specific database
cp -r database/data/ timescaledb-backup-$(date +%Y%m%d)/
cp -r database/auth/ postgres-auth-backup-$(date +%Y%m%d)/
```

## Restore

To restore from backup:
1. Stop all containers: `docker compose -f docker-compose.dev.yml down`
2. Replace folder contents with backup
3. Start containers: `docker compose -f docker-compose.dev.yml up -d`
