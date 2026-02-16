# API Reference - Device Registration & Approval

## Overview

The Device Registration & Approval API enables secure onboarding of IoT air quality sensors. Devices register themselves, admins review and approve/reject requests, and approved devices receive UUID-based MQTT credentials for data transmission.

## Base URL

```
Production: https://your-server.com/api/v1
Development: http://localhost:8000/api/v1
```

## Interactive Documentation

- **Swagger UI:** `/docs` - Interactive API explorer
- **ReDoc:** `/redoc` - Alternative documentation view
- **OpenAPI JSON:** `/api/v1/openapi.json` - Machine-readable spec

## Authentication

**Current:** None (public endpoints)
**Planned:** JWT Bearer tokens for admin endpoints

Admin endpoints (`/api/v1/admin/*`) will require authentication in future releases.

## Device Registration Endpoints

### POST /sensors/register

Register a new IoT device for air quality monitoring.

**Request:**
```json
POST /api/v1/sensors/register
Content-Type: application/json

{
  "timestamp": "2024-06-01T12:00:00Z",
  "timezone": "+0000",
  "device_uuid": "",
  "device_id": "AQS-A1B2C3D4E5F6",
  "api_version": "1.0"
}
```

**Response (202 Accepted):**
```json
{
  "status": "pending",
  "message": "Registration request received and pending admin approval",
  "device_id": "AQS-A1B2C3D4E5F6",
  "request_id": 42
}
```

**Rate Limit:** 2 requests/minute (global)

**Idempotency:** Duplicate pending requests return same `request_id`

## Admin Endpoints

### GET /admin/registrations

List all device registrations with filtering and pagination.

**Query Parameters:**
- `status` (optional): Filter by status (`pending`, `approved`, `rejected`)
- `skip` (optional): Pagination offset (default: 0)
- `limit` (optional): Max results (default: 100, max: 1000)

**Example:**
```bash
GET /api/v1/admin/registrations?status=pending&skip=0&limit=50
```

**Response (200 OK):**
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

### GET /admin/registrations/{id}

Get single registration by ID.

**Response (200 OK):**
```json
{
  "id": 42,
  "device_id": "AQS-A1B2C3D4E5F6",
  "api_version": "1.0",
  "request_timestamp": "2024-06-01T12:00:00Z",
  "request_timezone": "+0000",
  "status": "pending",
  "created_at": "2024-06-01T12:00:05Z",
  "updated_at": "2024-06-01T12:00:05Z"
}
```

### POST /admin/registrations/{id}/approve

Approve a device registration request.

**Request:**
```json
POST /api/v1/admin/registrations/42/approve
Content-Type: application/json

{
  "approved_by": "admin_username"
}
```

**Response (200 OK):**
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

**Actions Performed:**
1. Generates UUID v4 (cryptographically secure)
2. Creates MQTT user with UUID as username/password
3. Updates registration status to "approved"
4. Returns UUID and MQTT credentials

### POST /admin/registrations/{id}/reject

Reject a device registration request.

**Request:**
```json
POST /api/v1/admin/registrations/42/reject
Content-Type: application/json

{
  "rejected_by": "admin_username",
  "rejection_reason": "Unauthorized device - no purchase order found"
}
```

**Response (200 OK):**
```json
{
  "id": 42,
  "device_id": "AQS-A1B2C3D4E5F6",
  "status": "rejected",
  "rejection_reason": "Unauthorized device - no purchase order found"
}
```

**Security:** Device never receives rejection response (silent rejection prevents enumeration attacks).

## Error Responses

### 400 Bad Request
Invalid request data or validation error.

```json
{
  "detail": "Invalid status: foo. Must be: pending, approved, rejected"
}
```

### 404 Not Found
Resource not found.

```json
{
  "detail": "Registration 99999 not found"
}
```

### 422 Unprocessable Entity
Pydantic validation error.

```json
{
  "detail": [
    {
      "loc": ["body", "timezone"],
      "msg": "Timezone must be in format ±HHMM",
      "type": "value_error"
    }
  ]
}
```

### 429 Too Many Requests
Rate limit exceeded.

```json
{
  "detail": "Rate limit exceeded. Try again in 45 seconds."
}
```

### 500 Internal Server Error
Server error (e.g., MQTT user creation failed).

```json
{
  "detail": "Failed to create MQTT user: connection refused"
}
```

## Rate Limiting

**Registration Endpoint:**
- Limit: 2 requests per minute (global)
- Window: 60 seconds (sliding window)
- Implementation: Redis-backed counter
- Exceeding limit returns 429 with retry-after info

## Data Validation

### Device ID Format
Pattern: `[PREFIX]-[96BIT_HEX]`
- Prefix: 3-4 uppercase letters (e.g., `AQS`, `AQMS`)
- Hex: 12 hexadecimal characters (96-bit hardware ID)
- Example: `AQS-A1B2C3D4E5F6`

### Timezone Format
Pattern: `±HHMM`
- Examples: `+0000`, `-0500`, `+0800`
- Invalid: `UTC`, `EST`, `PST`

### Timestamp Format
ISO8601: `YYYY-MM-DDTHH:MM:SSZ`
- Example: `2024-06-01T12:00:00Z`

## Security

### Silent Rejection
Rejected devices never receive response to prevent:
- Device enumeration
- Information leakage
- Attack reconnaissance

### Audit Logging
All events logged:
- Registration requests (INFO)
- Approvals (INFO with admin username)
- Rejections (WARNING with reason)
- Validation failures (WARNING)

### UUID Generation
- Algorithm: UUID v4 (RFC 4122)
- Entropy: 122 bits (collision probability: ~5.3×10^36)
- Usage: Both MQTT username and password

## Code Examples

### cURL

**Register Device:**
```bash
curl -X POST https://your-server.com/api/v1/sensors/register \
  -H "Content-Type: application/json" \
  -d '{
    "timestamp": "2024-06-01T12:00:00Z",
    "timezone": "+0000",
    "device_uuid": "",
    "device_id": "AQS-A1B2C3D4E5F6",
    "api_version": "1.0"
  }'
```

**List Pending Registrations:**
```bash
curl https://your-server.com/api/v1/admin/registrations?status=pending
```

**Approve Registration:**
```bash
curl -X POST https://your-server.com/api/v1/admin/registrations/42/approve \
  -H "Content-Type: application/json" \
  -d '{"approved_by": "admin_user"}'
```

### Python

```python
import requests
from datetime import datetime, timezone

# Register device
response = requests.post(
    "https://your-server.com/api/v1/sensors/register",
    json={
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "timezone": "+0000",
        "device_uuid": "",
        "device_id": "AQS-A1B2C3D4E5F6",
        "api_version": "1.0"
    }
)
print(response.json())

# List pending registrations
response = requests.get(
    "https://your-server.com/api/v1/admin/registrations",
    params={"status": "pending"}
)
print(response.json())

# Approve registration
response = requests.post(
    "https://your-server.com/api/v1/admin/registrations/42/approve",
    json={"approved_by": "admin_user"}
)
print(response.json())
```

### JavaScript (Fetch API)

```javascript
// Register device
const response = await fetch('https://your-server.com/api/v1/sensors/register', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    timestamp: new Date().toISOString(),
    timezone: '+0000',
    device_uuid: '',
    device_id: 'AQS-A1B2C3D4E5F6',
    api_version: '1.0'
  })
});
const data = await response.json();
console.log(data);

// List pending registrations
const pendingResponse = await fetch(
  'https://your-server.com/api/v1/admin/registrations?status=pending'
);
const pendingData = await pendingResponse.json();
console.log(pendingData);

// Approve registration
const approveResponse = await fetch(
  'https://your-server.com/api/v1/admin/registrations/42/approve',
  {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ approved_by: 'admin_user' })
  }
);
const approveData = await approveResponse.json();
console.log(approveData);
```

## Support

- **Interactive Docs:** Visit `/docs` for Swagger UI
- **API Issues:** Check `/health` endpoint for system status
- **Technical Support:** Contact DevOps team
- **Security Concerns:** Report to security@your-domain.com
