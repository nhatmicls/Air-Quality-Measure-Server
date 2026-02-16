# FastAPI + WebSocket + MQTT Architecture for Real-Time Air Quality Monitoring

## Architecture Overview

```
┌─────────────┐         ┌──────────────┐         ┌─────────────────┐
│   Sensors   │ MQTT    │ MQTT Broker  │ MQTT    │   FastAPI App   │
│  (IoT Dev)  ├────────►│  (External)  ├────────►│   (async)       │
└─────────────┘         └──────────────┘         ├─────────────────┤
                                                 │ MQTT Subscriber │
                                                 │ WebSocket Server│
                                                 │ Redis (optional)│
                                                 └────────┬────────┘
                                                          │
                              ┌───────────────────────────┼───────────────────────────┐
                              │                           │                           │
                         ┌────▼───────┐          ┌────────▼────────┐        ┌────────▼────────┐
                         │ WebSocket   │          │ WebSocket       │        │ WebSocket       │
                         │ Client 1    │          │ Client 2        │        │ Client N        │
                         │ (React)     │          │ (Dashboard)     │        │ (Mobile)        │
                         └─────────────┘          └─────────────────┘        └─────────────────┘
```

**Components:**
1. **MQTT Broker**: External broker (Mosquitto, EMQX, etc.) receives sensor data
2. **FastAPI App**: Single point of aggregation with async MQTT client
3. **WebSocket Server**: Broadcasts filtered sensor data to connected clients
4. **Redis** (optional): Scales across multiple FastAPI instances via pub/sub
5. **React Frontend**: Subscribes to sensor topics via WebSocket

---

## WebSocket Connection Flow

```
Client                              Server
  │                                   │
  ├───── WebSocket /ws?token=xyz ────►│ validate JWT
  │                                   │
  ◄────── Accept Connection ──────────┤
  │                                   │
  ├─── {"action":"subscribe","sensors":["PM25","CO2"]} ─────►│ add to topic
  │                                   │
  ◄────── {"status":"subscribed"} ───┤
  │                                   │
  ◄────── {"type":"sensor_data", "sensor":"PM25", "value":42} ─────┤ (from MQTT)
  │                                   │
  ├────── {"type":"ping"} ────────────►│ heartbeat
  │                                   │
  ◄────── {"type":"pong"} ───────────┤
  │                                   │
  ├─── (close or inactivity) ────────►│ cleanup
```

**Key Points:**
- JWT token passed as query param: `/ws?token=<token>`
- Client sends subscription message with sensor list
- Server validates & tracks subscriptions in memory or Redis
- Heartbeat: server sends ping every 30-60s, client responds pong
- Graceful disconnect cleans up connection mappings

---

## MQTT → WebSocket Data Pipeline

**Option A: fastapi-mqtt (Recommended)**
```python
from fastapi import FastAPI, WebSocket
from fastapi_mqtt import FastAPIMQTT
from contextlib import asynccontextmanager

mqtt = FastAPIMQTT()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await mqtt.app_ready(app)
    yield
    await mqtt.app_shutdown(app)

app = FastAPI(lifespan=lifespan)
mqtt.init_app(app, broker="mosquitto", port=1883)

@mqtt.subscribe("sensors/+/data")
async def message_handler(client, topic, payload):
    # Parse MQTT message
    data = json.loads(payload.decode())
    sensor_id = topic.split('/')[1]

    # Broadcast to WebSocket clients interested in this sensor
    await broadcast_to_subscribers(sensor_id, data)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    client_id = str(uuid4())
    subscriptions = set()

    try:
        while True:
            msg = await websocket.receive_json()
            if msg["action"] == "subscribe":
                subscriptions.update(msg["sensors"])
                add_to_topic_map(client_id, subscriptions)
    except WebSocketDisconnect:
        cleanup_subscriber(client_id)

# Broadcast function stores messages per client subscription
TOPIC_SUBSCRIPTIONS = {}  # {client_id: {sensors}}
WEBSOCKET_CLIENTS = {}    # {client_id: websocket}

async def broadcast_to_subscribers(sensor_id, data):
    for client_id, subs in TOPIC_SUBSCRIPTIONS.items():
        if sensor_id in subs and client_id in WEBSOCKET_CLIENTS:
            try:
                await WEBSOCKET_CLIENTS[client_id].send_json({
                    "type": "sensor_data",
                    "sensor": sensor_id,
                    "value": data["value"],
                    "timestamp": data["timestamp"]
                })
            except Exception as e:
                cleanup_subscriber(client_id)
```

**Option B: asyncio-mqtt (aiomqtt) - Lighter Weight**
```python
import asyncio
from aiomqtt import Client

async def mqtt_listener():
    async with Client("mosquitto") as client:
        await client.subscribe("sensors/+/data")
        async for message in client.messages:
            sensor_id = message.topic.split('/')[1]
            payload = json.loads(message.payload.decode())
            await broadcast_to_subscribers(sensor_id, payload)

# Run in background task
@app.on_event("startup")
async def startup():
    asyncio.create_task(mqtt_listener())
```

**Trade-offs:**
- `fastapi-mqtt`: Better lifecycle management, decorator-based, less code
- `aiomqtt`: Pure asyncio, more control, explicit error handling

---

## Pub/Sub Pattern for Selective Subscriptions

**In-Memory (Single Process, <100 concurrent)**
```python
from collections import defaultdict

client_subscriptions: dict[str, set] = {}      # {client_id: {sensors}}
websocket_clients: dict[str, WebSocket] = {}   # {client_id: ws}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    client_id = str(uuid4())
    await websocket.accept()
    websocket_clients[client_id] = websocket

    try:
        while True:
            msg = await websocket.receive_json()
            if msg["action"] == "subscribe":
                client_subscriptions[client_id] = set(msg["sensors"])
            elif msg["action"] == "unsubscribe":
                client_subscriptions[client_id].difference_update(msg["sensors"])
    finally:
        del websocket_clients[client_id]
        del client_subscriptions[client_id]

async def broadcast_to_subscribers(sensor_id: str, data: dict):
    for client_id, subs in client_subscriptions.items():
        if sensor_id in subs:
            try:
                await websocket_clients[client_id].send_json({
                    "type": "sensor_data",
                    "sensor": sensor_id,
                    **data
                })
            except Exception:
                pass  # Client disconnected
```

**Scaled (Redis Pub/Sub, Multi-Process)**
```python
import aioredis

redis = await aioredis.create_redis_pool('redis://localhost')

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    client_id = str(uuid4())
    await websocket.accept()
    subscriptions = set()

    try:
        while True:
            msg = await websocket.receive_json()
            if msg["action"] == "subscribe":
                subscriptions = set(msg["sensors"])
                await redis.sadd(f"subs:{client_id}", *subscriptions)
                await websocket.send_json({"status": "subscribed", "sensors": list(subscriptions)})
    finally:
        await redis.delete(f"subs:{client_id}")

async def redis_broadcast():
    """Subscribe to Redis and forward to local clients"""
    async with redis.pubsub() as pubsub:
        # Client tracks which sensors to broadcast locally
        pass

# MQTT handler publishes to Redis
async def message_handler(sensor_id, data):
    await redis.publish(f"sensor:{sensor_id}", json.dumps(data))
```

---

## Authentication & Security

**JWT Validation on Connection**
```python
from fastapi.security import HTTPBearer, HTTPAuthCredentials

async def verify_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4001, reason="No token provided")
        return

    user = await verify_token(token)
    if not user:
        await websocket.close(code=4002, reason="Invalid token")
        return

    await websocket.accept()
    # Rest of handler...
```

**Optional Token Blacklist (Redis)**
```python
async def revoke_token(token: str):
    await redis.setex(f"blacklist:{token}", 3600, "true")

async def verify_token(token: str) -> dict:
    if await redis.get(f"blacklist:{token}"):
        return None
    # Decode and return payload
```

---

## Connection Management & Heartbeat

**Server-Side Heartbeat**
```python
import asyncio

async def heartbeat_task(websocket: WebSocket, client_id: str, interval: int = 30):
    try:
        while True:
            await asyncio.sleep(interval)
            await websocket.send_json({"type": "ping"})
    except Exception:
        cleanup_subscriber(client_id)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    client_id = str(uuid4())
    await websocket.accept()

    # Start heartbeat task
    heartbeat = asyncio.create_task(heartbeat_task(websocket, client_id))

    try:
        while True:
            msg = await websocket.receive_json()
            if msg.get("type") == "pong":
                continue  # Acknowledge pong
            # Handle other messages
    except WebSocketDisconnect:
        heartbeat.cancel()
        cleanup_subscriber(client_id)
```

**Automatic Ping/Pong (Uvicorn Config)**
```bash
uvicorn main:app --ws-ping-interval 30 --ws-ping-timeout 60
```

---

## Error Handling & Reconnection

**Graceful Disconnect**
```python
from starlette.websockets import WebSocketDisconnect

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    client_id = str(uuid4())
    await websocket.accept()

    try:
        while True:
            data = await websocket.receive_text()
            # Process
    except WebSocketDisconnect:
        logger.info(f"Client {client_id} disconnected")
        cleanup_subscriber(client_id)
    except Exception as e:
        logger.error(f"Error: {e}")
        try:
            await websocket.close(code=1011, reason="Server error")
        except:
            pass
        cleanup_subscriber(client_id)

def cleanup_subscriber(client_id: str):
    websocket_clients.pop(client_id, None)
    client_subscriptions.pop(client_id, None)
```

**Client-Side Reconnection (React)**
```javascript
class WebSocketClient {
  constructor(url, onMessage) {
    this.url = url;
    this.onMessage = onMessage;
    this.retries = 0;
    this.maxRetries = 5;
  }

  connect() {
    this.ws = new WebSocket(this.url);
    this.ws.onmessage = (event) => this.onMessage(JSON.parse(event.data));
    this.ws.onclose = () => this.reconnect();
  }

  reconnect() {
    if (this.retries < this.maxRetries) {
      const delay = Math.pow(2, this.retries) * 1000;
      setTimeout(() => {
        this.retries++;
        this.connect();
      }, delay);
    }
  }
}
```

---

## Scaling & Performance

**Single Instance (100-500 concurrent)**
- In-memory connection tracking
- Direct MQTT subscription
- Suitable for most deployments
- Memory: ~1-5MB per connection

**Multiple Instances (500-10K concurrent)**
Use Redis Pub/Sub for coordination:
```python
async def broadcast_via_redis(sensor_id: str, data: dict):
    await redis.publish(f"sensor:{sensor_id}", json.dumps(data))

# Each instance subscribes to Redis topics
async def subscribe_redis():
    pubsub = await redis.pubsub()
    await pubsub.subscribe("sensor:*")
    async for msg in pubsub.iter():
        if msg["type"] == "message":
            sensor_id = msg["channel"].decode().split(":")[1]
            forward_to_local_subscribers(sensor_id, msg["data"])
```

**Load Balancer Setup**
```
Client → Load Balancer (sticky sessions) → FastAPI Instance 1,2,3...
         ↓ (all instances share Redis)
         Redis Pub/Sub (central coordination)
         ↓
         MQTT Broker (single source of truth)
```

**Performance Tips:**
- Use `uvicorn --workers=1 --ws-per-message-deflate=false` (WebSocket compression adds latency)
- Keep message payload <4KB
- Redis can handle 10K-20K concurrent connections comfortably
- Monitor connection count: `redis> CLIENT LIST | wc -l`

---

## File Structure & Best Practices

```
app/
├── main.py                    # Entry point, lifespan
├── config.py                  # MQTT, Redis settings
├── schemas.py                 # Pydantic models
├── mqtt/
│   └── client.py              # MQTT subscriber logic
├── websocket/
│   ├── manager.py             # Connection & subscription tracking
│   ├── handlers.py            # WebSocket route handlers
│   └── auth.py                # JWT verification
└── api/
    ├── sensors.py             # REST endpoints (historical data)
    └── alerts.py              # Alert management
```

**Key Implementation Checklist:**
- [ ] JWT validation before accepting WebSocket
- [ ] Graceful error handling with try/finally
- [ ] Cleanup subscriptions on disconnect
- [ ] Heartbeat mechanism (30-60s interval)
- [ ] Reconnection timeout: 60-120s per attempt
- [ ] MQTT async client with lifespan context manager
- [ ] Redis pub/sub if scaling horizontally
- [ ] Logging for debugging
- [ ] Rate limiting on REST API endpoints

---

## References

FastAPI WebSocket Documentation:
- [WebSockets - FastAPI](https://fastapi.tiangolo.com/advanced/websockets/)
- [How to Implement WebSockets in FastAPI (2026)](https://oneuptime.com/blog/post/2026-02-02-fastapi-websockets/view)

MQTT Integration:
- [fastapi-mqtt GitHub](https://github.com/sabuhish/fastapi-mqtt)
- [asyncio-mqtt PyPI](https://pypi.org/project/asyncio-mqtt/)
- [Python MQTT Clients 2025 Guide](https://www.emqx.com/en/blog/comparision-of-python-mqtt-client)

Pub/Sub Patterns:
- [fastapi-websocket-pubsub](https://github.com/permitio/fastapi_websocket_pubsub)
- [Scaling WebSockets with Redis & FastAPI](https://medium.com/@nandagopal05/scaling-websockets-with-pub-sub-using-python-redis-fastapi-b16392ffe291)

Authentication:
- [Securing WebSocket with JWT](https://hexshift.medium.com/securing-websocket-connections-with-fastapi-and-jwt-64b4e0d6a604)

Scaling & Performance:
- [Scale FastAPI WebSocket Servers](https://hexshift.medium.com/how-to-scale-fastapi-websocket-servers-without-losing-state-6462b43c638c)
- [Recommended Scalable WebSocket Libraries 2026](https://github.com/fastapi/fastapi/discussions/14807)
