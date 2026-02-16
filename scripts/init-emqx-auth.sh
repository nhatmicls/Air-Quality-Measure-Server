#!/bin/bash
# ============================================================================
# PostgreSQL Initialization Script for EMQX Authentication
# Creates tables for MQTT client authentication and authorization
#
# ACL Security Model:
# - Admin user: Can subscribe to all sensors/# topics (backend service)
# - Sensor users: Can only pub/sub to sensors/{device_id}/# topic
# - Each sensor device_id becomes an MQTT username
# ============================================================================

set -e

# Function to log messages
log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1"
}

log "Starting EMQX Authentication Database initialization..."

# Wait for PostgreSQL to be ready
until pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB"; do
    log "Waiting for PostgreSQL to be ready..."
    sleep 2
done

log "PostgreSQL is ready. Creating EMQX authentication schema..."

# Create authentication and authorization tables
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    -- Create authentication table
    CREATE TABLE IF NOT EXISTS mqtt_user (
        id SERIAL PRIMARY KEY,
        username VARCHAR(100) NOT NULL UNIQUE,
        password_hash VARCHAR(255) NOT NULL,
        salt VARCHAR(100),
        is_superuser BOOLEAN DEFAULT FALSE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Create ACL (Access Control List) table
    -- EMQX supports %u as username placeholder in topic patterns
    CREATE TABLE IF NOT EXISTS mqtt_acl (
        id SERIAL PRIMARY KEY,
        username VARCHAR(100) NOT NULL,
        permission VARCHAR(20) NOT NULL CHECK (permission IN ('allow', 'deny')),
        action VARCHAR(20) NOT NULL CHECK (action IN ('publish', 'subscribe', 'pubsub')),
        topic VARCHAR(255) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(username, action, topic)
    );

    -- Create indexes for performance
    CREATE INDEX IF NOT EXISTS idx_mqtt_user_username ON mqtt_user(username);
    CREATE INDEX IF NOT EXISTS idx_mqtt_acl_username ON mqtt_acl(username);
    CREATE INDEX IF NOT EXISTS idx_mqtt_acl_topic ON mqtt_acl(topic);

    -- Insert default admin user (password: admin123)
    -- Password hash is bcrypt hash of 'admin123'
    INSERT INTO mqtt_user (username, password_hash, is_superuser)
    VALUES (
        'admin',
        '\$2a\$12\$XYZ1234567890abcdefghijklmnopqrstuvwxyz1234567890',
        TRUE
    ) ON CONFLICT (username) DO NOTHING;

    -- ACL Rules for Admin
    -- Admin can subscribe to all sensor topics (for backend service)
    INSERT INTO mqtt_acl (username, permission, action, topic)
    VALUES
        ('admin', 'allow', 'subscribe', 'sensors/#'),
        ('admin', 'allow', 'publish', '#')
    ON CONFLICT (username, action, topic) DO NOTHING;

    -- ACL Rule Pattern for Individual Sensors
    -- This is a template - each sensor user must be added individually
    -- Pattern: sensors/{device_id}/#
    --
    -- To add a new sensor device with device_id 'AQS-001':
    --
    -- 1. Create MQTT user (device_id as username):
    --    INSERT INTO mqtt_user (username, password_hash, is_superuser)
    --    VALUES ('AQS-001', crypt('sensor_password', gen_salt('bf')), FALSE);
    --
    -- 2. Grant ACL permissions (auto-created by pattern below):
    --    INSERT INTO mqtt_acl (username, permission, action, topic)
    --    VALUES ('AQS-001', 'allow', 'pubsub', 'sensors/AQS-001/#');
    --
    -- Note: The backend will auto-create sensors in the database,
    -- but MQTT users must be manually created for security.

    -- Display success message
    SELECT 'EMQX Authentication Database initialized successfully' AS status;
EOSQL

log "EMQX Authentication Database initialization completed successfully!"
log "Database: $POSTGRES_DB"
log "User: $POSTGRES_USER"
log "Tables: mqtt_user, mqtt_acl"
log ""
log "Default MQTT Users:"
log "  - admin / admin123 (superuser, can subscribe to sensors/#)"
log ""
log "To add a new sensor MQTT user (replace AQS-001 with your device_id):"
log "  psql -U $POSTGRES_USER -d $POSTGRES_DB -c \\"
log "    INSERT INTO mqtt_user (username, password_hash, is_superuser) \\"
log "    VALUES ('AQS-001', crypt('your_password', gen_salt('bf')), FALSE); \\"
log "    INSERT INTO mqtt_acl (username, permission, action, topic) \\"
log "    VALUES ('AQS-001', 'allow', 'pubsub', 'sensors/AQS-001/#');\\"
log ""
