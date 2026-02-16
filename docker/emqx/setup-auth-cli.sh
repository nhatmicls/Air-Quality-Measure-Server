#!/bin/bash
# ============================================================================
# EMQX PostgreSQL Authentication Setup (using CLI)
# Configures EMQX to use PostgreSQL for authentication and authorization
# ============================================================================

set -e

log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1"
}

log "Configuring EMQX PostgreSQL Authentication using CLI..."

# Configure PostgreSQL authentication
emqx ctl authentication create \
  --mechanism=password-based \
  --backend=postgresql \
  --enable=true \
  --password-hash-algorithm='{"name":"bcrypt"}' \
  --server='postgres-auth:5432' \
  --database='emqx_auth' \
  --username='emqx_auth' \
  --password='emqx_auth_pass_123' \
  --query='SELECT password_hash AS password_hash, salt, is_superuser FROM mqtt_user WHERE username = ${username} LIMIT 1' \
  || log "Authentication configuration may already exist"

log "Configuring PostgreSQL Authorization (ACL)..."

# Configure PostgreSQL authorization
emqx ctl authorization create \
  --type=postgresql \
  --enable=true \
  --server='postgres-auth:5432' \
  --database='emqx_auth' \
  --username='emqx_auth' \
  --password='emqx_auth_pass_123' \
  --query='SELECT permission, action, topic FROM mqtt_acl WHERE username = ${username}' \
  || log "Authorization configuration may already exist"

log "EMQX authentication configured successfully!"
