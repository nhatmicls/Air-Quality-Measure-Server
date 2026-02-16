# MQTT Test Suite

Comprehensive tests for MQTT connectivity, ACL enforcement, and data flow.

**Note**: Currently running in development mode with authentication disabled for easier testing. Some auth-specific tests may be skipped or adjusted accordingly.

## Test Files

- **test_mqtt_connection.py**: Tests MQTT broker connections with various credentials
- **test_mqtt_acl.py**: Tests ACL (Access Control List) enforcement for topic permissions
- **test_mqtt_data_flow.py**: End-to-end tests for sensor data publishing and processing

## Prerequisites

1. **EMQX Broker Running**:
   ```bash
   docker-compose -f docker-compose.dev.yml up -d emqx postgres-auth
   ```

2. **Install Test Dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   # Or install test dependencies separately:
   pip install pytest pytest-asyncio paho-mqtt aiomqtt
   ```

3. **Database Initialized**:
   - TimescaleDB and PostgreSQL Auth databases must be running
   - MQTT users (admin) must exist in auth database

## Running Tests

### Run All MQTT Tests

```bash
cd backend
pytest tests/mqtt/ -v
```

### Run Specific Test File

```bash
pytest tests/mqtt/test_mqtt_connection.py -v
pytest tests/mqtt/test_mqtt_acl.py -v
pytest tests/mqtt/test_mqtt_data_flow.py -v
```

### Run Specific Test

```bash
pytest tests/mqtt/test_mqtt_connection.py::TestMQTTConnection::test_admin_connection_success -v
```

### Run with Coverage

```bash
pytest tests/mqtt/ --cov=app/services/mqtt_client --cov-report=html
```

## Test Configuration

Tests use these default connection settings (from `conftest.py`):

- **Broker Host**: `localhost`
- **Broker Port**: `1883`
- **Admin User**: `admin` / `admin123`

## Skipped Tests

Some ACL tests are marked as `@pytest.mark.skip` because they require:

1. Pre-created sensor MQTT users in the auth database
2. Specific ACL rules configured

To run these tests:

1. Create a test sensor user:
   ```sql
   docker exec -it aqms_postgres_auth psql -U emqx_auth -d emqx_auth -c \
   "INSERT INTO mqtt_user VALUES (DEFAULT, 'TEST-SENSOR-001', crypt('test_password_123', gen_salt('bf')), NULL, FALSE, NOW(), NOW()); \
    INSERT INTO mqtt_acl VALUES (DEFAULT, 'TEST-SENSOR-001', 'allow', 'pubsub', 'sensors/TEST-SENSOR-001/#', NOW());"
   ```

2. Remove `@pytest.mark.skip` decorator from tests

3. Run tests:
   ```bash
   pytest tests/mqtt/test_mqtt_acl.py -v
   ```

## Expected Test Results

### Connection Tests
- ✅ Admin can connect with valid credentials
- ⚠️ Invalid credentials are rejected (requires authentication enabled)
- ⚠️ No credentials are rejected (requires authentication enabled)
- ✅ Connection timeout on invalid host

### ACL Tests
- ✅ Admin can subscribe to `sensors/#`
- ✅ Admin can publish to any topic
- ⏭️ Sensor can publish to own topic (requires sensor user)
- ⏭️ Sensor CANNOT publish to other sensor's topic (requires sensor user)
- ⏭️ Sensor CANNOT subscribe to all `sensors/#` (requires sensor user)

### Data Flow Tests
- ✅ Publish sensor data in correct JSON format
- ✅ Subscribe and receive sensor data
- ✅ AQI calculation data validation
- ✅ Malformed JSON handling
- ✅ Empty message handling
- ✅ Async publish and subscribe

## Troubleshooting

### Connection Refused Errors

If tests fail with connection refused:

1. Check EMQX is running:
   ```bash
   docker ps | grep emqx
   ```

2. Check EMQX logs:
   ```bash
   docker logs aqms_mqtt
   ```

3. Verify port 1883 is accessible:
   ```bash
   nc -zv localhost 1883
   ```

### Authentication Failures

If admin connection fails:

1. Verify admin user exists:
   ```bash
   docker exec -it aqms_postgres_auth psql -U emqx_auth -d emqx_auth -c \
   "SELECT username, is_superuser FROM mqtt_user WHERE username = 'admin';"
   ```

2. Check ACL entries:
   ```bash
   docker exec -it aqms_postgres_auth psql -U emqx_auth -d emqx_auth -c \
   "SELECT * FROM mqtt_acl WHERE username = 'admin';"
   ```

### Docker Network Issues

If localhost doesn't work, try:

```bash
# Get EMQX container IP
docker inspect aqms_mqtt | grep IPAddress

# Update tests to use container IP instead of localhost
```

## Writing New Tests

Template for new MQTT test:

```python
def test_my_mqtt_feature(self, mqtt_broker_host, mqtt_broker_port, admin_credentials):
    """Test description."""
    client = mqtt.Client(client_id="test_client_id")
    client.username_pw_set(admin_credentials["username"], admin_credentials["password"])

    result = {"success": False}

    def on_connect(client, userdata, flags, rc):
        if rc == 0:
            # Test logic here
            result["success"] = True
        client.disconnect()

    client.on_connect = on_connect

    try:
        client.connect(mqtt_broker_host, mqtt_broker_port, keepalive=60)
        client.loop_start()
        time.sleep(2)
        client.loop_stop()

        assert result["success"], "Test assertion message"

    finally:
        client.disconnect()
```

## Continuous Integration

Add to CI pipeline:

```yaml
- name: Run MQTT Tests
  run: |
    pytest tests/mqtt/ -v --junitxml=test-results.xml
```
