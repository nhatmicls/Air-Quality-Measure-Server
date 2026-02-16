#!/bin/bash
# ============================================================================
# TimescaleDB Initialization Script
# Enables TimescaleDB extension and creates initial database structure
# ============================================================================

set -e

# Function to log messages
log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1"
}

log "Starting TimescaleDB initialization..."

# Wait for PostgreSQL to be ready
until pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB"; do
    log "Waiting for PostgreSQL to be ready..."
    sleep 2
done

log "PostgreSQL is ready. Enabling TimescaleDB extension..."

# Enable TimescaleDB extension
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    -- Enable TimescaleDB extension
    CREATE EXTENSION IF NOT EXISTS timescaledb;

    -- Create schema for air quality data
    CREATE SCHEMA IF NOT EXISTS aqms;

    -- Grant permissions
    GRANT ALL PRIVILEGES ON SCHEMA aqms TO $POSTGRES_USER;

    -- Display success message
    SELECT 'TimescaleDB initialized successfully' AS status;
EOSQL

log "TimescaleDB initialization completed successfully!"
log "Database: $POSTGRES_DB"
log "User: $POSTGRES_USER"
log "Extension: TimescaleDB enabled"
