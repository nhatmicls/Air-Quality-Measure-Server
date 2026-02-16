# Admin Registration Management Guide

## Overview

Administrators review and approve/reject device registration requests to control which sensors can send data to the air quality monitoring system. This guide explains the admin workflow and best practices.

## Quick Start

1. Access admin dashboard: `/admin/registrations`
2. Review pending registrations
3. Approve authorized devices or reject unauthorized ones
4. Share MQTT credentials with device owners (approved devices)

## Admin API Endpoints

### List All Registrations

**Endpoint:** `GET /api/v1/admin/registrations`

**Query Parameters:**
- `status`: Filter by status (`pending`, `approved`, `rejected`)
- `skip`: Pagination offset (default: 0)
- `limit`: Max results (default: 100)

**Example:**
```bash
# List all pending registrations
curl https://your-server.com/api/v1/admin/registrations?status=pending

# List approved with pagination
curl https://your-server.com/api/v1/admin/registrations?status=approved&skip=0&limit=50
```

**Response:**
```json
{
  "total": 15,
  "registrations": [
    {
      "id": 42,
      "device_id": "AQS-A1B2C3D4E5F6",
      "api_version": "1.0",
      "request_timestamp": "2024-06-01T12:00:00Z",
      "request_timezone": "+0000",
      "status": "pending",
      "created_at": "2024-06-01T12:00:05Z"
    }
  ]
}
```

### Get Single Registration

**Endpoint:** `GET /api/v1/admin/registrations/{id}`

**Example:**
```bash
curl https://your-server.com/api/v1/admin/registrations/42
```

### Approve Registration

**Endpoint:** `POST /api/v1/admin/registrations/{id}/approve`

**Request Body:**
```json
{
  "approved_by": "admin_username"
}
```

**Example:**
```bash
curl -X POST https://your-server.com/api/v1/admin/registrations/42/approve \
  -H "Content-Type: application/json" \
  -d '{"approved_by": "john_admin"}'
```

**Response:**
```json
{
  "id": 42,
  "device_id": "AQS-A1B2C3D4E5F6",
  "device_uuid": "550e8400-e29b-41d4-a716-446655440000",
  "status": "approved",
  "mqtt_credentials": {
    "username": "550e8400-e29b-41d4-a716-446655440000",
    "password": "550e8400-e29b-41d4-a716-446655440000",
    "topic": "sensors/550e8400-e29b-41d4-a716-446655440000/#",
    "broker": "emqx:1883"
  }
}
```

**What Happens:**
1. Server generates UUID v4 (cryptographically secure)
2. Creates MQTT user with UUID as username/password
3. Updates registration status to "approved"
4. Logs approval with admin username
5. Returns UUID and MQTT credentials

**IMPORTANT:** Save MQTT credentials! Share with device owner via secure channel (encrypted email, password manager, etc.).

### Reject Registration

**Endpoint:** `POST /api/v1/admin/registrations/{id}/reject`

**Request Body:**
```json
{
  "rejected_by": "admin_username",
  "rejection_reason": "Detailed reason for rejection"
}
```

**Example:**
```bash
curl -X POST https://your-server.com/api/v1/admin/registrations/42/reject \
  -H "Content-Type: application/json" \
  -d '{
    "rejected_by": "john_admin",
    "rejection_reason": "Unauthorized device - no purchase order found"
  }'
```

**Response:**
```json
{
  "id": 42,
  "device_id": "AQS-A1B2C3D4E5F6",
  "status": "rejected",
  "rejection_reason": "Unauthorized device - no purchase order found"
}
```

**What Happens:**
1. Registration marked as "rejected"
2. Rejection reason logged for audit trail
3. Device **NEVER** receives response (silent rejection)
4. Device continues polling, thinking request is still pending

**Security Rationale:** Silent rejection prevents attackers from enumerating valid devices or learning about system internals.

## Decision Workflow

### Before Approving

**Verify Device Authorization:**
- [ ] Check device_id matches expected format
- [ ] Verify device is on approved hardware list
- [ ] Confirm timezone matches expected deployment location
- [ ] Check for existing registration with same device_id
- [ ] Validate with procurement/deployment records

**Red Flags (Consider Rejection):**
- Unknown device_id prefix
- Suspicious timezone (e.g., China timezone for US deployment)
- Duplicate device_id
- Test/debugging device_ids in production
- Recent batch of similar suspicious requests

### Approval Checklist

When approving a device:
1. Click "Approve" button
2. **IMMEDIATELY copy MQTT credentials** (shown once)
3. Save credentials in password manager or secure documentation
4. Share credentials with device owner/technician via secure channel:
   - Encrypted email (PGP/S/MIME)
   - Password manager (1Password, LastPass share)
   - Secure messaging (Signal, encrypted Slack DM)
5. Update deployment documentation with:
   - Device ID
   - UUID
   - Approval date
   - Deployed location
   - Admin who approved

### Rejection Guidelines

**Valid Rejection Reasons:**
- "Unauthorized device - no purchase order"
- "Test device - not for production use"
- "Duplicate registration - existing device with same ID"
- "Wrong deployment region - device allocated elsewhere"
- "Security concern - suspicious activity pattern"
- "Hardware model not approved for this network"

**Bad Rejection Reasons (Too Vague):**
- "No"
- "Rejected"
- "Don't know"

**Include Context:**
- Ticket numbers
- Reference IDs
- Contact person
- Follow-up actions

## Best Practices

### Security

**Access Control:**
- Limit admin access to authorized personnel only
- Use strong, unique passwords for admin accounts
- Enable 2FA/MFA when available (future feature)
- Log all admin actions (automatic)
- Review audit logs weekly

**Approval Discipline:**
- Never approve unknown devices "just to see what happens"
- When uncertain, reject and request more information
- Maintain "default deny" posture
- Document all approval decisions

**Credential Management:**
- Never send credentials via unencrypted email
- Never post credentials in Slack/Teams without encryption
- Use password managers for sharing
- Revoke compromised credentials immediately (requires device re-registration)

### Operational Excellence

**Regular Review:**
- Check pending registrations daily (or set up notifications)
- Review approved devices monthly
- Audit rejected registrations for patterns
- Monitor rate limit violations (may indicate attack)

**Communication:**
- Notify device owners of approval/rejection decisions
- Provide clear rejection reasons
- Establish SLA for registration processing (e.g., <4 hours)
- Create ticket system for registration appeals

**Documentation:**
- Maintain device registry (spreadsheet or CMDB)
- Document deployment locations
- Track warranty/support information
- Record approval chain-of-custody

### Troubleshooting

**MQTT User Creation Fails:**

Check EMQX auth database:
```bash
docker exec -it aqms-postgres-auth psql -U emqx_auth -d emqx_auth \
  -c "SELECT username FROM mqtt_user WHERE username = '{uuid}';"
```

Manually create user if needed:
```sql
INSERT INTO mqtt_user (username, password_hash, is_superuser)
VALUES ('{uuid}', crypt('{uuid}', gen_salt('bf')), FALSE);

INSERT INTO mqtt_acl (username, permission, action, topic)
VALUES ('{uuid}', 'allow', 'pubsub', 'sensors/{uuid}/#');
```

**Cannot Approve Already Processed Registration:**
- **Error:** "Registration already approved/rejected"
- **Cause:** Registration already processed
- **Solution:** Check Approved/Rejected tabs for existing entry
- **If Needed:** Contact admin to create new registration or reset device

**Device Not Appearing After Approval:**
- Verify MQTT user created successfully
- Check device received UUID (ask device owner)
- Verify device using correct broker address
- Check firewall rules allow MQTT traffic

## Monitoring & Alerts

**Key Metrics to Track:**
- Pending registration queue size
- Average approval time
- Rejection rate
- MQTT connection success rate after approval
- Rate limit violations

**Alert Conditions:**
- Pending registrations > 10 (backlog)
- Rejection rate > 20% (potential attack or misconfiguration)
- Multiple registrations from same device_id in short time
- MQTT connection failures > 50% (system issue)

**Dashboard Checks:**
- Review pending queue: Daily
- Audit approved devices: Weekly
- Review rejection patterns: Weekly
- Check system logs: As needed

## Compliance & Audit

**Audit Trail:**
All admin actions are automatically logged:
- Registration approvals (timestamp, admin username, device details)
- Registration rejections (timestamp, admin username, reason)
- Device validation failures (security log)
- Rate limit violations

**Compliance Requirements:**
- Maintain 90-day log retention minimum
- Export audit logs monthly for archival
- Review access logs quarterly
- Document approval authority delegation

**Data Privacy:**
- Device IDs may contain sensitive information
- Follow data protection regulations (GDPR, CCPA)
- Implement data retention policies
- Secure admin credentials per compliance standards

## Future Enhancements

Planned features for future releases:
- **Bulk Operations:** Approve/reject multiple devices at once
- **Auto-Approval Rules:** Based on device_id patterns or pre-registration
- **Webhook Notifications:** Notify device owners automatically
- **Advanced Filtering:** By location, date range, API version
- **Role-Based Access:** Different permission levels for admins
- **Approval Workflows:** Multi-stage approvals for sensitive deployments

## Support

For admin issues:
- System errors: Check `/health` endpoint
- API documentation: `/docs` (Swagger UI)
- Technical support: Contact DevOps team
- Security concerns: Report to security@your-domain.com

**Include in Support Requests:**
- Registration ID
- Device ID
- Error messages
- Steps to reproduce
- Admin username
