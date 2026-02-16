# EMQX MQTT Broker Configuration

This directory contains EMQX configuration files for PostgreSQL-based authentication and authorization.

## Configuration Files

### cluster.hocon
EMQX 5.x HOCON format configuration for:
- **PostgreSQL Authentication**: Uses bcrypt password hashing
- **PostgreSQL Authorization (ACL)**: Topic-based access control

### Connection Details
- **Auth Database**: postgres-auth:5432
- **Database Name**: emqx_auth
- **Username**: emqx_auth
- **Password**: emqx_auth_pass_123

## Authentication

Configured to use the `mqtt_user` table:
```sql
SELECT password_hash, salt, is_superuser
FROM mqtt_user
WHERE username = ${username}
LIMIT 1
```

**Default Credentials:**
- Username: `admin`
- Password: `admin123`
- Superuser: Yes
- Can subscribe to: `sensors/#`

## Authorization (ACL)

Uses the `mqtt_acl` table:
```sql
SELECT permission, action, topic
FROM mqtt_acl
WHERE username = ${username}
```

**ACL Rules:**
- Admin: Can subscribe to `sensors/#` and publish to `#`
- Sensors: Each sensor gets restricted access to `sensors/{device_uuid}/#`

## Adding New MQTT Users

When a device is approved via the admin panel:
1. UUID is generated
2. MQTT user is auto-created in auth database
3. ACL rule is created: `sensors/{uuid}/#` with `pubsub` permission
4. Credentials returned to admin: username = UUID, password = UUID

## Troubleshooting

### Check EMQX Status
```bash
docker exec aqms-emqx-dev emqx ctl status
```

### Check Authentication
```bash
docker exec aqms-emqx-dev emqx ctl authn list
```

### Check Authorization
```bash
docker exec aqms-emqx-dev emqx ctl authz list
```

### View EMQX Logs
```bash
docker logs aqms-emqx-dev
```

### Test MQTT Connection
```bash
# Install mosquitto-clients
# mosquitto_sub -h localhost -p 1883 -u admin -P admin123 -t 'sensors/#'
```

## Dashboard Access

- URL: http://localhost:18083
- Username: `admin`
- Password: `public`

Note: Dashboard credentials are different from MQTT credentials.

## Configuration Persistence

The `cluster.hocon` file is mounted read-only into the container at:
```
/opt/emqx/data/configs/cluster.hocon
```

Changes to this file require EMQX restart:
```bash
docker-compose -f docker-compose.dev.yml restart emqx
```
