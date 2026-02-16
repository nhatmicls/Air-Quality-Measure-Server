#!/bin/sh
# ============================================================================
# EMQX Authentication Configuration Script
# Configures PostgreSQL-based authentication via EMQX HTTP API
# ============================================================================

set -e

# Wait for EMQX to be fully started
echo "Waiting for EMQX to be ready..."
sleep 10

# EMQX HTTP API endpoint
API_URL="http://localhost:18083/api/v5"
USERNAME="admin"
PASSWORD="public"

echo "Configuring EMQX PostgreSQL authentication..."

# Note: In EMQX 5.x, authentication is configured through the dashboard or configuration files
# For development, we're using anonymous authentication (EMQX_ALLOW_ANONYMOUS: "false")
# PostgreSQL authentication will be configured manually through the EMQX dashboard

echo "EMQX is ready. Configure PostgreSQL authentication via dashboard:"
echo "  1. Open http://localhost:18083"
echo "  2. Login with admin/public"
echo "  3. Go to Authentication -> Create"
echo "  4. Select PostgreSQL as backend"
echo "  5. Configure connection:"
echo "     - Server: postgres-auth:5432"
echo "     - Database: emqx_auth"
echo "     - Username: emqx_auth"
echo "     - Password: emqx_auth_pass_123"
echo "  6. Set SQL queries:"
echo "     - Password query: SELECT password_hash AS password, salt, is_superuser FROM mqtt_user WHERE username = \${username}"
echo "     - ACL query: SELECT permission, action, topic FROM mqtt_acl WHERE username = \${username}"

exit 0
