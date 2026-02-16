# Device Integration Guide

## Overview

Devices must register with the server before sending air quality data. This guide explains the registration workflow and MQTT connection setup for IoT air quality sensors.

## Registration Workflow

### Step 1: Send Registration Request

**Endpoint:** `POST /api/v1/sensors/register`

**Request Body:**
```json
{
  "timestamp": "2024-06-01T12:00:00Z",
  "timezone": "+0000",
  "device_uuid": "",
  "device_id": "AQS-A1B2C3D4E5F6",
  "api_version": "1.0"
}
```

**Fields:**
- `timestamp`: Current device time (ISO8601 format)
- `timezone`: Timezone offset (±HHMM format, e.g., "+0000", "-0500", "+0800")
- `device_uuid`: **MUST be empty string** on first registration
- `device_id`: Your unique device identifier (format: 3-4 char prefix + 12-char hex from 96-bit STM32 ID)
  - Example: `AQS-A1B2C3D4E5F6` (AQS = Air Quality Sensor)
- `api_version`: API version (use "1.0")

**Response (202 Accepted):**
```json
{
  "status": "pending",
  "message": "Registration request received and pending admin approval",
  "device_id": "AQS-A1B2C3D4E5F6",
  "request_id": 42
}
```

**Important Notes:**
- If admin rejects your request, you will NOT receive any response (silent rejection for security)
- Registration requests are rate-limited to 2 per minute globally
- Duplicate requests return the same `request_id` (idempotent)

### Step 2: Wait for Admin Approval

Devices must re-send the registration request periodically to check approval status:

**Polling Strategy:**
- Send registration request every 30-60 seconds
- If response contains `device_uuid` (non-empty), you're approved!
- If response still says "pending", continue polling
- If no response (HTTP error or timeout), you've been rejected

**Approval Response:**
```json
{
  "status": "approved",
  "device_uuid": "550e8400-e29b-41d4-a716-446655440000",
  "device_id": "AQS-A1B2C3D4E5F6",
  "mqtt_credentials": {
    "username": "550e8400-e29b-41d4-a716-446655440000",
    "password": "550e8400-e29b-41d4-a716-446655440000",
    "topic": "sensors/550e8400-e29b-41d4-a716-446655440000/#",
    "broker": "emqx:1883"
  }
}
```

**Save the `device_uuid`!** This is your permanent device credential. Store it securely in non-volatile memory.

### Step 3: Connect to MQTT Broker

**MQTT Credentials:**
- **Username:** `{device_uuid}` (the UUID you received)
- **Password:** `{device_uuid}` (same as username)
- **Broker:** `mqtt://your-server.com:1883` (or `mqtts://your-server.com:8883` for TLS)
- **Topic:** `sensors/{device_uuid}/#`

**Example (ESP32 - Arduino):**
```cpp
#include <PubSubClient.h>
#include <WiFi.h>

const char* mqtt_server = "your-server.com";
const int mqtt_port = 1883;
const char* device_uuid = "550e8400-e29b-41d4-a716-446655440000";
const char* device_id = "AQS-A1B2C3D4E5F6";

WiFiClient espClient;
PubSubClient client(espClient);

void setup() {
  client.setServer(mqtt_server, mqtt_port);
  if (client.connect("ESP32Client", device_uuid, device_uuid)) {
    Serial.println("MQTT Connected");
  }
}

void publishData() {
  String topic = "sensors/" + String(device_uuid) + "/data";
  String payload = "{\"timestamp\":\"2024-06-01T12:00:00Z\",\"timezone\":\"+0000\",\"device_uuid\":\"" + String(device_uuid) + "\",\"device_id\":\"" + String(device_id) + "\",\"api_version\":\"1.0\",\"data\":{\"pm25\":25.5,\"temperature\":22.0,\"humidity\":60.0}}";
  client.publish(topic.c_str(), payload.c_str());
}
```

**Example (Python - paho-mqtt):**
```python
import paho.mqtt.client as mqtt
import json
from datetime import datetime, timezone

device_uuid = "550e8400-e29b-41d4-a716-446655440000"
device_id = "AQS-A1B2C3D4E5F6"

client = mqtt.Client()
client.username_pw_set(device_uuid, device_uuid)
client.connect("your-server.com", 1883, 60)

topic = f"sensors/{device_uuid}/data"
payload = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "timezone": "+0000",
    "device_uuid": device_uuid,
    "device_id": device_id,
    "api_version": "1.0",
    "data": {
        "pm25": 25.5,
        "pm10": 50.0,
        "temperature": 22.0,
        "humidity": 60.0
    }
}

client.publish(topic, json.dumps(payload))
```

### Step 4: Send Sensor Data

**Required Data Format:**
```json
{
  "timestamp": "2024-06-01T12:00:00Z",
  "timezone": "+0000",
  "device_uuid": "550e8400-e29b-41d4-a716-446655440000",
  "device_id": "AQS-A1B2C3D4E5F6",
  "api_version": "1.0",
  "data": {
    "pm25": 25.5,
    "pm10": 50.0,
    "pm1": 12.0,
    "temperature": 22.0,
    "humidity": 60.0,
    "pressure": 1013.25,
    "co2": 400,
    "voc": 150,
    "battery_level": 85,
    "signal_strength": -45
  }
}
```

**Required Fields (ALL must be present):**
- `timestamp`: ISO8601 timestamp (device time)
- `timezone`: ±HHMM format
- `device_uuid`: Your approved UUID
- `device_id`: Your device ID (must match registration)
- `api_version`: "1.0"
- `data`: Sensor measurements (object with any sensor-specific fields)

**Optional Data Fields:**
All sensor measurements are optional - send only what your device measures:
- `pm25`, `pm10`, `pm1`: Particulate matter (µg/m³)
- `temperature`: Temperature (°C)
- `humidity`: Relative humidity (%)
- `pressure`: Atmospheric pressure (hPa)
- `co2`, `co`, `no2`, `o3`, `so2`: Gas concentrations (ppm)
- `voc`: Volatile organic compounds (ppb)
- `battery_level`: Battery percentage (0-100)
- `signal_strength`: WiFi/cellular signal (dBm)

**Server Validation:**
- Server validates `device_uuid` exists in approved registrations
- Server validates `device_id` matches UUID registration (both must belong to same device)
- Invalid data is **silently rejected** (no error response, logged only)
- This prevents information leakage to unauthorized devices

## Troubleshooting

### Registration Issues

**429 Too Many Requests:**
- **Cause:** Exceeding 2 registration requests per minute globally
- **Solution:** Wait 60 seconds before retrying
- **Prevention:** Implement exponential backoff (30s, 60s, 120s...)

**400 Bad Request:**
- **Cause:** Invalid data format (e.g., wrong timezone format, non-empty UUID, invalid device_id)
- **Solution:** Check request format matches specification exactly
- **Common Errors:**
  - device_uuid not empty string
  - timezone not in ±HHMM format (e.g., "UTC" is invalid)
  - device_id doesn't match pattern `[PREFIX]-[12-CHAR-HEX]`

### MQTT Connection Issues

**Connection Refused:**
- Check UUID is correct (copy-paste from approval response)
- Verify broker address and port (1883 for TCP, 8883 for TLS)
- Ensure device is approved (wait for approval response)
- Check firewall allows outbound MQTT connections

**Authentication Failed:**
- Username and password must both be the device_uuid
- UUID is case-sensitive
- No extra spaces or characters

### Data Not Appearing

**Silent Rejection:**
- Verify `device_uuid` and `device_id` match approved registration
- Check ALL required fields are present in data
- Validate timestamp format (must be ISO8601: `YYYY-MM-DDTHH:MM:SSZ`)
- Validate timezone format (must be ±HHMM: `+0000`, `-0500`, etc.)
- Check server logs (contact admin if needed)

**Data Format Errors:**
- All required fields must be present
- Timestamps must be ISO8601 format
- Numbers must be numeric (not strings)
- Do not include extra fields at root level (only timestamp, timezone, device_uuid, device_id, api_version, data)

## Security Best Practices

### Credential Storage
- **Store device_uuid in secure, encrypted storage**
- Use hardware security modules (HSM) if available
- Never hardcode credentials in firmware source code
- Implement secure boot and firmware signing

### Communication Security
- Use TLS/SSL for MQTT (port 8883) in production
- Validate server certificates
- Implement certificate pinning if possible
- Use mutual TLS (mTLS) for enhanced security

### Registration Security
- Implement exponential backoff for retries (prevents DoS)
- Log all registration attempts locally for debugging
- Detect and alert on repeated registration failures
- Rotate device_id if compromised (requires re-registration)

### Operational Security
- Monitor for abnormal rejection rates
- Implement watchdog timer for stuck registration loops
- Alert on unexpected UUID changes
- Validate server responses (check JSON structure)

## Example Implementation Checklist

- [ ] Generate unique device_id from hardware ID
- [ ] Implement registration request with proper format
- [ ] Add polling logic with exponential backoff
- [ ] Securely store device_uuid when approved
- [ ] Implement MQTT connection with UUID credentials
- [ ] Format sensor data according to specification
- [ ] Add validation for all required fields
- [ ] Implement error handling and logging
- [ ] Test with rate limiting (don't spam server)
- [ ] Add TLS/SSL for production deployment

## Support

For issues or questions:
- Check server status: `GET /health`
- Review API documentation: `https://your-server.com/docs`
- Contact system administrator with:
  - Device ID
  - Request timestamp
  - Error messages or logs
  - Registration request_id (if received)
