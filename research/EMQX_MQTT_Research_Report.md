# EMQX MQTT Broker Setup & Optimization for Air Quality Monitoring
**Research Report** | Generated: 2026-02-15

---

## 1. Docker Installation & Configuration

### Quick Start
```bash
docker run -d --name emqx \
  -p 1883:1883 \
  -p 8883:8883 \
  -p 8083:8083 \
  -p 8084:8084 \
  -p 18083:18083 \
  emqx/emqx:5.7
```

### Docker Compose for Dev + Prod
```yaml
version: '3.8'
services:
  emqx:
    image: emqx/emqx:5.7
    ports:
      - "1883:1883"    # MQTT
      - "8883:8883"    # MQTT TLS
      - "8083:8083"    # WebSocket
      - "8084:8084"    # WebSocket Secure
      - "18083:18083"  # Dashboard
    environment:
      EMQX_NAME: emqx@127.0.0.1
      EMQX_HOST: 127.0.0.1
      EMQX_DASHBOARD__DEFAULT_PASSWORD: public
      EMQX_ALLOW_ANONYMOUS: "false"
      EMQX_LOADED_PLUGINS: emqx_recon,emqx_retainer,emqx_management
    volumes:
      - emqx_data:/opt/emqx/data
      - emqx_logs:/opt/emqx/log
      - ./emqx.conf:/opt/emqx/etc/emqx.conf:ro
    networks:
      - air_quality_net

volumes:
  emqx_data:
  emqx_logs:

networks:
  air_quality_net:
```

**Key Ports:**
- 1883: MQTT (unencrypted)
- 8883: MQTT over TLS
- 8083/8084: WebSocket variants
- 18083: Admin dashboard (http://localhost:18083)

---

## 2. Topic Structure & ACL Design

### Recommended Topic Hierarchy
```
sensors/{sensor_id}/metrics/{metric_type}
sensors/{sensor_id}/status
sensors/{sensor_id}/config
```

**Example Topics for 14 Metrics:**
- `sensors/outdoor-01/metrics/pm25`
- `sensors/outdoor-01/metrics/pm10`
- `sensors/outdoor-01/metrics/temp`
- `sensors/indoor-room-1/metrics/co2`
- `sensors/indoor-room-1/status` → JSON with battery, signal, uptime

### File-Based ACL Configuration (`acl.conf`)
```acl
{allow, {user, "sensor_.*"}, subscribe, ["sensors/+/metrics/+", "sensors/+/status", "sensors/+/config"]}.
{allow, {user, "sensor_.*"}, publish, ["sensors/+/metrics/+", "sensors/+/status"]}.
{allow, {user, "backend_service"}, subscribe, ["sensors/#"]}.
{allow, {user, "backend_service"}, publish, ["sensors/+/config"]}.
{deny, all}.
```

**EMQX Config (`emqx.conf`):**
```conf
authorization {
  sources = [
    {
      type = file
      path = "etc/acl.conf"
    }
  ]
}
```

**Dynamic ACL via HTTP:** Use EMQX HTTP API for runtime device management instead of file-based for 100+ sensors.

---

## 3. Authentication Setup

### Built-in User Database (Dev)
```bash
emqx ctl users add sensor_outdoor_01 sensor_pass_123
emqx ctl users add backend_service backend_pass_456
```

### JWT Token Authentication (Recommended)
```conf
authentication {
  enable = true
  backends = [
    {
      type = jwt
      secret = "your-secret-key"
      algorithm = hmac_sha256
      claim_as_username = "sub"
    }
  ]
}
```

### Password Hashing
```conf
password_hash_algorithm = bcrypt
```

---

## 4. QoS & Message Persistence

### QoS Strategy for Air Quality Data
- **Sensor Metrics (1sec/10min):** QoS 1 (guaranteed delivery, balanced overhead)
- **Status/Config Messages:** QoS 1
- **Non-critical alerts:** QoS 0 (if bandwidth critical)

### Configuration
```conf
mqtt {
  max_qos_allowed = 2
  max_in_flight = 32000
}

durability {
  enable = true
  backend = rocksdb
  storage_type = both  # Memory + disk
  max_retained_messages = 10000
}
```

### For High Throughput (1000 sensors)
- Use RocksDB for persistence (default)
- Enable session durability for QoS 1/2
- Monitor disk I/O; for 100-1000 sensors with 14 metrics, ~50-200 MB/day retained

---

## 5. Retained Messages for Sensor Status

```conf
retainer {
  enable = true
  storage_type = both
  max_retained_messages = 10000
  expiry_interval = 24h
}
```

**Usage Pattern:**
```
Sensor publishes: topic=sensors/outdoor-01/status, retain=true, payload={"battery": 85, "signal": -72, "uptime": 3600}
→ New subscribers immediately get last known state
```

**Topic Retention Rules:**
- `sensors/+/status` → 24h retention
- `sensors/+/config` → permanent (no expiry)
- `sensors/+/metrics/+` → 1h retention (save disk space)

---

## 6. Rule Engine for Data Routing

### Simple Rule: Store Sensor Metrics to Database
```sql
SELECT
  clientid as sensor_id,
  topic,
  payload.temperature as temperature,
  payload.humidity as humidity,
  now_timestamp('millisecond') as timestamp
FROM "sensors/+/metrics/+"
WHERE is_not_null(payload.temperature)
```

**Action: Store to PostgreSQL**
```yaml
resources:
  - type: postgresql
    name: air_quality_db
    config:
      server: "postgres:5432"
      username: mqtt_user
      password: secure_pass
      database: air_quality
      pool_size: 8

rules:
  - name: store_metrics
    sql: "SELECT ... FROM sensors/+/metrics/+"
    actions:
      - name: store_to_postgres
        resource: air_quality_db
        sql: |
          INSERT INTO sensor_metrics (sensor_id, metric_type, value, timestamp)
          VALUES ('${sensor_id}', '${metric}', ${value}, ${timestamp})
```

### Conditional Rule: Alert on High PM2.5
```sql
SELECT
  clientid as sensor_id,
  payload.pm25 as pm25,
  now_timestamp('millisecond') as timestamp
FROM "sensors/+/metrics/pm25"
WHERE payload.pm25 > 150
```

**Action: Republish to alerts topic**
```yaml
actions:
  - type: republish
    topic: "alerts/high_pm25"
    payload: '{"sensor_id": "${sensor_id}", "value": ${pm25}}'
```

---

## 7. FastAPI Backend Integration

### MQTT Client Setup (asyncio-mqtt)
```python
from fastapi import FastAPI
from contextlib import asynccontextmanager
import asyncio_mqtt as aiomqtt

class MQTTManager:
    def __init__(self, broker_url: str = "localhost", port: int = 1883):
        self.broker_url = broker_url
        self.port = port
        self.client = None

    async def connect(self):
        self.client = aiomqtt.Client(
            hostname=self.broker_url,
            port=self.port,
            username="backend_service",
            password="backend_pass_456",
            protocol=aiomqtt.ProtocolVersion.V311
        )
        await self.client.connect()

    async def subscribe_and_process(self, topic: str):
        async with self.client.messages() as messages:
            await self.client.subscribe(topic)
            async for message in messages:
                # Process message
                print(f"Topic: {message.topic}, Payload: {message.payload.decode()}")

mqtt_manager = MQTTManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await mqtt_manager.connect()
    yield
    await mqtt_manager.client.disconnect()

app = FastAPI(lifespan=lifespan)

@app.websocket("/ws/sensors")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    # Stream sensor data via WebSocket
```

### Alternative: fastapi-mqtt Library (Simpler)
```python
from fastapi_mqtt import FastMQTT
app = FastAPI()
mqtt = FastMQTT(config=MQTTConfig(host="emqx"))
mqtt.init_app(app)

@mqtt.on_message()
async def message_handler(client, topic: str, payload: bytes):
    message = json.loads(payload)
    # Process and store in DB
    await store_sensor_data(message)

@mqtt.subscribe("sensors/+/metrics/+")
async def metric_handler(client, topic, payload, qos, properties):
    pass
```

---

## 8. Performance & Security Recommendations

### Performance Tuning
| Scenario | Setting | Value |
|----------|---------|-------|
| **100 sensors** | `listener.tcp.acceptors` | 16 |
| **500+ sensors** | `node.dist_buffer_size` | 32MB |
| **1000+ sensors** | Disable swap | `swapoff -a` |
| **High throughput** | QoS 1 preferred | Lower CPU than QoS 2 |
| **Max in-flight** | `max_in_flight` | 32000 |

### System Limits
```bash
# /etc/security/limits.conf
emqx soft nofile 1048576
emqx hard nofile 1048576
```

### Security Checklist
- [ ] Enable TLS/SSL (port 8883): generate certificates or use Let's Encrypt
- [ ] Disable anonymous auth: `EMQX_ALLOW_ANONYMOUS: "false"`
- [ ] Use JWT tokens for sensors instead of static passwords
- [ ] Implement rate limiting per sensor ID
- [ ] Enable monitoring via Prometheus metrics endpoint
- [ ] Separate ACLs: sensors can only publish metrics, only backend can configure
- [ ] Rotate credentials quarterly
- [ ] Monitor disk usage (retained messages, session data)

### Monitoring Integration
```bash
# Prometheus scrape config
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'emqx'
    static_configs:
      - targets: ['localhost:18083']
    metrics_path: '/api/v5/metrics'
```

---

## 9. Quick Deployment Checklist

- [ ] Clone EMQX docker-compose config (dev + prod)
- [ ] Configure ACL for sensor device groups
- [ ] Set up authentication (JWT recommended)
- [ ] Enable durability & persistence for QoS 1
- [ ] Configure rule engine for database routing
- [ ] Test with 10-50 sensor simulators
- [ ] Load test to 1000 concurrent sensors (throughput validation)
- [ ] Implement FastAPI MQTT client
- [ ] Set up TLS certificates
- [ ] Enable monitoring/alerting
- [ ] Document topic namespace for sensor registration

---

## References

- [EMQX Docker Deployment Guide](https://docs.emqx.com/en/emqx/latest/deploy/install-docker.html)
- [How to Run EMQX MQTT Broker in Docker](https://oneuptime.com/blog/post/2026-02-08-how-to-run-emqx-mqtt-broker-in-docker/view)
- [EMQX Access Control & ACL](https://docs.emqx.com/en/emqx/latest/access-control/authz/file.html)
- [MQTT QoS Explained](https://www.emqx.com/en/blog/introduction-to-mqtt-qos)
- [MQTT Retained Messages Guide](https://www.emqx.com/en/blog/mqtt5-features-retain-message)
- [EMQX Rule Engine Data Integration](https://docs.emqx.com/en/emqx/latest/data-integration/rules.html)
- [MQTT to PostgreSQL Integration](https://www.emqx.com/en/blog/mqtt-to-postgresql)
- [Python MQTT Clients Comparison](https://www.emqx.com/en/blog/comparision-of-python-mqtt-client)
- [FastAPI-MQTT Library](https://sabuhish.github.io/fastapi-mqtt/)
- [EMQX TLS/SSL Security](https://docs.emqx.com/en/emqx/latest/network/emqx-mqtt-tls.html)
- [EMQX Performance Tuning](https://docs.emqx.com/en/emqx/latest/performance/tune.html)
- [Tuning EMQX to One Million Connections](https://www.infracloud.io/blogs/scale-emqx-one-million-connections-kubernetes/)
- [asyncio-mqtt Python Library](https://pypi.org/project/asyncio-mqtt/)

---

## Unresolved Questions

1. **Data archival strategy:** Will sensor metrics be archived after 30 days, or kept indefinitely in PostgreSQL?
2. **Cluster deployment:** EMQX single-node sufficient for 1000 sensors, or multi-node cluster needed for HA?
3. **Sensor provisioning:** Automated device registration (EMQX HTTP API) vs. pre-configured device credentials?
4. **Alerting system:** Will rule engine publish to alerts topic, or push directly to external alerting service?
