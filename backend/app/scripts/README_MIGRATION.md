# Sensor UUID Migration Guide

## Overview
Migrate existing sensors to UUID-based registration system.

## Pre-Migration Checklist

- [ ] Backup database: `docker exec aqms-timescaledb-dev pg_dump -U aqms_user air_quality > backup.sql`
- [ ] Verify EMQX auth database is running
- [ ] Verify Redis is running
- [ ] Review migration script: `app/scripts/migrate_existing_sensors.py`

## Run Migration

```bash
# Step 1: Run database schema migration (if not already done)
docker exec -it aqms-backend-dev alembic upgrade head

# Step 2: Run data migration script
docker exec -it aqms-backend-dev python -m app.scripts.migrate_existing_sensors

# Step 3: Verify migration
docker exec -it aqms-timescaledb-dev psql -U aqms_user -d air_quality \
  -c "SELECT id, device_id, device_uuid, registration_id FROM aqms.sensors;"

# Step 4: Verify MQTT users created
docker exec -it aqms-postgres-auth psql -U emqx_auth -d emqx_auth \
  -c "SELECT username FROM mqtt_user WHERE username LIKE '%-%';"
```

## Post-Migration

- [ ] Verify all sensors have UUIDs
- [ ] Verify all registrations created (status=approved)
- [ ] Verify MQTT users created
- [ ] Test sensor data ingestion with new UUIDs
- [ ] Update device firmware with new UUIDs (if needed)

## Rollback

If migration fails:

```bash
# Rollback database
docker exec -it aqms-backend-dev alembic downgrade -1

# Restore from backup
docker exec -i aqms-timescaledb-dev psql -U aqms_user air_quality < backup.sql
```

## Troubleshooting

**MQTT user creation fails:**
- Check EMQX auth DB connection
- Manually create MQTT users:
  ```sql
  INSERT INTO mqtt_user (username, password_hash, is_superuser)
  VALUES ('{uuid}', crypt('{uuid}', gen_salt('bf')), FALSE);

  INSERT INTO mqtt_acl (username, permission, action, topic)
  VALUES ('{uuid}', 'allow', 'pubsub', 'sensors/{uuid}/#');
  ```

**Sensors missing UUIDs:**
- Re-run migration script (idempotent)
- Check migration logs for errors

**Device stopped sending data:**
- Verify MQTT user exists
- Verify device has new UUID credentials
- Check validation logs: `docker logs aqms-backend-dev | grep "validation failed"`

## Migration Results

After running the migration, document the results:

- Total sensors migrated: _______
- Successful migrations: _______
- Failed migrations: _______
- MQTT users created: _______
- Issues encountered: _______
