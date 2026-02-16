#!/bin/bash
# ============================================================================
# EMQX PostgreSQL Authentication Setup Script
# Configures EMQX to use PostgreSQL for authentication and authorization
# ============================================================================

set -e

log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1"
}

log "Waiting for EMQX to be ready..."
sleep 10

# EMQX API endpoint
EMQX_API="http://localhost:18083/api/v5"
AUTH_HEADER="Authorization: Basic $(echo -n 'admin:public' | base64)"

log "Configuring PostgreSQL Authentication..."

# Create PostgreSQL authentication
curl -X POST "${EMQX_API}/authentication" \
  -H "Content-Type: application/json" \
  -H "${AUTH_HEADER}" \
  -d '{
    "mechanism": "password_based",
    "backend": "postgresql",
    "enable": true,
    "password_hash_algorithm": {
      "name": "bcrypt"
    },
    "server": "postgres-auth:5432",
    "database": "emqx_auth",
    "username": "emqx_auth",
    "password": "emqx_auth_pass_123",
    "auto_reconnect": true,
    "pool_size": 8,
    "query": "SELECT password_hash AS password_hash, salt, is_superuser FROM mqtt_user WHERE username = ${username} LIMIT 1",
    "query_timeout": "5s"
  }' || log "Authentication already configured or error occurred"

log "Configuring PostgreSQL Authorization (ACL)..."

# Create PostgreSQL authorization
curl -X POST "${EMQX_API}/authorization/sources" \
  -H "Content-Type: application/json" \
  -H "${AUTH_HEADER}" \
  -d '{
    "type": "postgresql",
    "enable": true,
    "server": "postgres-auth:5432",
    "database": "emqx_auth",
    "username": "emqx_auth",
    "password": "emqx_auth_pass_123",
    "auto_reconnect": true,
    "pool_size": 8,
    "query": "SELECT permission, action, topic FROM mqtt_acl WHERE username = ${username}"
  }' || log "Authorization already configured or error occurred"

log "EMQX authentication configuration completed!"
log "Backend can now connect using admin/admin123"
