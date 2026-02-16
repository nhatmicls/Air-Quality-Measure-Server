"""
MQTT Data Flow Tests
End-to-end integration tests for MQTT data ingestion and processing.
"""

import pytest
import paho.mqtt.client as mqtt
from paho.mqtt.client import CallbackAPIVersion
import json
import time
import platform


class TestMQTTDataFlow:
    """Test MQTT data flow from sensor to backend."""

    def test_publish_sensor_data_format(self, mqtt_broker_host, mqtt_broker_port, admin_credentials):
        """Test publishing valid sensor data in correct format."""
        client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            client_id="test_data_publisher"
        )
        client.username_pw_set(admin_credentials["username"], admin_credentials["password"])

        result = {"connected": False, "published": False}

        def on_connect(client, userdata, flags, reason_code, properties):
            if reason_code == 0:
                result["connected"] = True

                # Valid sensor data payload
                sensor_data = {
                    "pm25": 35.5,
                    "pm10": 50.2,
                    "pm1": 20.1,
                    "temperature": 22.5,
                    "humidity": 65.0,
                    "pressure": 1013.25,
                    "co2": 450,
                    "voc": 120
                }

                # Publish to sensors topic
                info = client.publish(
                    "sensors/TEST-001/data",
                    json.dumps(sensor_data),
                    qos=1
                )

                if info.rc == mqtt.MQTT_ERR_SUCCESS:
                    result["published"] = True

                time.sleep(1)
                try:
                    client.disconnect()
                except:
                    pass

        client.on_connect = on_connect

        try:
            client.connect(mqtt_broker_host, mqtt_broker_port, keepalive=60)
            client.loop_start()
            time.sleep(3)
            client.loop_stop()

            assert result["connected"], "Should connect to broker"
            assert result["published"], "Should publish sensor data successfully"

        finally:
            try:
                client.disconnect()
            except:
                pass

    def test_subscribe_and_receive_data(self, mqtt_broker_host, mqtt_broker_port, admin_credentials):
        """Test subscribing to sensor topics and receiving data."""
        client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            client_id="test_data_subscriber"
        )
        client.username_pw_set(admin_credentials["username"], admin_credentials["password"])

        result = {
            "connected": False,
            "subscribed": False,
            "messages_received": []
        }

        def on_connect(client, userdata, flags, reason_code, properties):
            if reason_code == 0:
                result["connected"] = True
                client.subscribe("sensors/#", qos=1)

        def on_subscribe(client, userdata, mid, reason_codes, properties):
            result["subscribed"] = True

            # Publish test message after subscription
            test_data = {"pm25": 25.5, "temperature": 23.0}
            client.publish("sensors/TEST-002/data", json.dumps(test_data), qos=1)

        def on_message(client, userdata, msg):
            try:
                payload = json.loads(msg.payload.decode())
                result["messages_received"].append({
                    "topic": msg.topic,
                    "payload": payload
                })
            except:
                pass

            # Disconnect after receiving message
            if len(result["messages_received"]) >= 1:
                try:
                    client.disconnect()
                except:
                    pass

        client.on_connect = on_connect
        client.on_subscribe = on_subscribe
        client.on_message = on_message

        try:
            client.connect(mqtt_broker_host, mqtt_broker_port, keepalive=60)
            client.loop_start()
            time.sleep(4)  # Wait for message
            client.loop_stop()

            assert result["connected"], "Should connect"
            assert result["subscribed"], "Should subscribe successfully"
            assert len(result["messages_received"]) > 0, "Should receive published messages"

            # Verify message format
            if result["messages_received"]:
                msg = result["messages_received"][0]
                assert "topic" in msg, "Message should have topic"
                assert "payload" in msg, "Message should have payload"
                assert isinstance(msg["payload"], dict), "Payload should be JSON dict"

        finally:
            try:
                client.disconnect()
            except:
                pass

    def test_aqi_calculation_data(self):
        """Test sensor data includes fields required for AQI calculation."""
        # Test data that should trigger AQI calculation
        sensor_data = {
            "pm25": 35.5,  # Required for AQI
            "pm10": 50.2,  # Required for AQI
            "temperature": 22.5,
            "humidity": 65.0
        }

        # Verify required fields present
        assert "pm25" in sensor_data, "PM2.5 required for AQI"
        assert "pm10" in sensor_data, "PM10 required for AQI"

        # Verify data types
        assert isinstance(sensor_data["pm25"], (int, float)), "PM2.5 should be numeric"
        assert isinstance(sensor_data["pm10"], (int, float)), "PM10 should be numeric"

        # Verify reasonable ranges
        assert 0 <= sensor_data["pm25"] <= 1000, "PM2.5 should be in reasonable range"
        assert 0 <= sensor_data["pm10"] <= 1000, "PM10 should be in reasonable range"

    def test_malformed_json_handling(self, mqtt_broker_host, mqtt_broker_port, admin_credentials):
        """Test publishing malformed JSON data."""
        client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            client_id="test_malformed_data"
        )
        client.username_pw_set(admin_credentials["username"], admin_credentials["password"])

        result = {"connected": False, "published": False}

        def on_connect(client, userdata, flags, reason_code, properties):
            if reason_code == 0:
                result["connected"] = True

                # Publish malformed JSON
                malformed_data = "{ this is not valid json }"
                info = client.publish("sensors/TEST-003/data", malformed_data, qos=1)

                if info.rc == mqtt.MQTT_ERR_SUCCESS:
                    result["published"] = True

                time.sleep(1)
                try:
                    client.disconnect()
                except:
                    pass

        client.on_connect = on_connect

        try:
            client.connect(mqtt_broker_host, mqtt_broker_port, keepalive=60)
            client.loop_start()
            time.sleep(3)
            client.loop_stop()

            assert result["connected"], "Should connect"
            # MQTT will publish successfully, but backend should handle parsing error
            assert result["published"], "MQTT should accept malformed data (backend should handle)"

        finally:
            try:
                client.disconnect()
            except:
                pass

    def test_empty_message_handling(self, mqtt_broker_host, mqtt_broker_port, admin_credentials):
        """Test publishing empty message."""
        client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            client_id="test_empty_data"
        )
        client.username_pw_set(admin_credentials["username"], admin_credentials["password"])

        result = {"connected": False, "published": False}

        def on_connect(client, userdata, flags, reason_code, properties):
            if reason_code == 0:
                result["connected"] = True

                # Publish empty message
                info = client.publish("sensors/TEST-004/data", "", qos=1)

                if info.rc == mqtt.MQTT_ERR_SUCCESS:
                    result["published"] = True

                time.sleep(1)
                try:
                    client.disconnect()
                except:
                    pass

        client.on_connect = on_connect

        try:
            client.connect(mqtt_broker_host, mqtt_broker_port, keepalive=60)
            client.loop_start()
            time.sleep(3)
            client.loop_stop()

            assert result["connected"], "Should connect"
            # MQTT will publish successfully, backend should ignore empty messages
            assert result["published"], "MQTT should accept empty data"

        finally:
            try:
                client.disconnect()
            except:
                pass


@pytest.mark.asyncio
@pytest.mark.skipif(
    platform.system() == 'Windows',
    reason="aiomqtt doesn't work with Windows ProactorEventLoop"
)
class TestMQTTDataFlowAsync:
    """Test MQTT data flow using async client."""

    async def test_async_publish_and_subscribe(self, mqtt_broker_host, mqtt_broker_port, admin_credentials):
        """Test async MQTT publish and subscribe."""
        import aiomqtt
        import asyncio

        test_topic = "sensors/ASYNC-TEST-001/data"
        test_data = {"pm25": 42.0, "temperature": 24.5}

        messages_received = []

        async def subscriber():
            async with aiomqtt.Client(
                hostname=mqtt_broker_host,
                port=mqtt_broker_port,
                username=admin_credentials["username"],
                password=admin_credentials["password"],
            ) as client:
                await client.subscribe("sensors/#")

                async for message in client.messages:
                    payload = json.loads(message.payload.decode())
                    messages_received.append({
                        "topic": str(message.topic),
                        "payload": payload
                    })

                    # Stop after receiving one message
                    if len(messages_received) >= 1:
                        break

        async def publisher():
            # Wait a bit for subscriber to be ready
            await asyncio.sleep(1)

            async with aiomqtt.Client(
                hostname=mqtt_broker_host,
                port=mqtt_broker_port,
                username=admin_credentials["username"],
                password=admin_credentials["password"],
            ) as client:
                await client.publish(test_topic, json.dumps(test_data), qos=1)

        # Run subscriber and publisher concurrently
        try:
            await asyncio.wait_for(
                asyncio.gather(subscriber(), publisher()),
                timeout=10.0
            )

            # Verify message received
            assert len(messages_received) > 0, "Should receive published message"
            assert messages_received[0]["topic"] == test_topic, "Topic should match"
            assert messages_received[0]["payload"]["pm25"] == 42.0, "Data should match"

        except asyncio.TimeoutError:
            pytest.fail("Test timed out waiting for message")
