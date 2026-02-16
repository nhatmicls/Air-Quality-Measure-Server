"""
MQTT Connection Tests
Tests for MQTT broker connections with different credentials.
"""

import pytest
import paho.mqtt.client as mqtt
from paho.mqtt.client import CallbackAPIVersion
import time
import sys
import platform


class TestMQTTConnection:
    """Test MQTT broker connections."""

    def test_admin_connection_success(self, mqtt_broker_host, mqtt_broker_port, admin_credentials):
        """Test admin can connect with valid credentials."""
        client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            client_id="test_admin_client"
        )
        client.username_pw_set(admin_credentials["username"], admin_credentials["password"])

        connection_result = {"connected": False}

        def on_connect(client, userdata, flags, reason_code, properties):
            if reason_code == 0:
                connection_result["connected"] = True
            client.disconnect()

        client.on_connect = on_connect

        try:
            client.connect(mqtt_broker_host, mqtt_broker_port, keepalive=60)
            client.loop_start()
            time.sleep(3)  # Wait for connection
            client.loop_stop()

            assert connection_result["connected"], "Admin should connect successfully"

        finally:
            try:
                client.disconnect()
            except:
                pass

    def test_invalid_credentials_rejected(self, mqtt_broker_host, mqtt_broker_port, invalid_credentials):
        """Test connection fails with invalid credentials."""
        client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            client_id="test_invalid_client"
        )
        client.username_pw_set(invalid_credentials["username"], invalid_credentials["password"])

        connection_result = {"rc": None}

        def on_connect(client, userdata, flags, reason_code, properties):
            connection_result["rc"] = reason_code
            try:
                client.disconnect()
            except:
                pass

        client.on_connect = on_connect

        try:
            client.connect(mqtt_broker_host, mqtt_broker_port, keepalive=60)
            client.loop_start()
            time.sleep(3)  # Wait for connection attempt
            client.loop_stop()

            # rc should not be 0 (connection refused)
            assert connection_result["rc"] != 0, "Invalid credentials should be rejected"
            # Common rejection codes: 4 (bad username/password), 5 (not authorized)
            assert connection_result["rc"] in [4, 5], f"Expected auth failure, got rc={connection_result['rc']}"

        finally:
            try:
                client.disconnect()
            except:
                pass

    def test_no_credentials_rejected(self, mqtt_broker_host, mqtt_broker_port):
        """Test connection fails without credentials."""
        client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            client_id="test_no_auth_client"
        )

        connection_result = {"rc": None}

        def on_connect(client, userdata, flags, reason_code, properties):
            connection_result["rc"] = reason_code
            try:
                client.disconnect()
            except:
                pass

        client.on_connect = on_connect

        try:
            client.connect(mqtt_broker_host, mqtt_broker_port, keepalive=60)
            client.loop_start()
            time.sleep(3)  # Wait for connection attempt
            client.loop_stop()

            # Should fail without credentials
            assert connection_result["rc"] != 0, "Connection without credentials should be rejected"

        finally:
            try:
                client.disconnect()
            except:
                pass

    def test_connection_timeout(self, mqtt_broker_port):
        """Test connection timeout with unreachable broker."""
        client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            client_id="test_timeout_client"
        )

        connection_result = {"connected": False, "failed": False}

        def on_connect(client, userdata, flags, reason_code, properties):
            if reason_code == 0:
                connection_result["connected"] = True
            try:
                client.disconnect()
            except:
                pass

        client.on_connect = on_connect

        try:
            # Try to connect to invalid host (should timeout or fail)
            with pytest.raises(Exception):
                client.connect("invalid-host-that-does-not-exist", mqtt_broker_port, keepalive=5)
                client.loop_start()
                time.sleep(3)
                client.loop_stop()

        except:
            pass  # Expected to fail

        assert not connection_result["connected"], "Should not connect to invalid host"


@pytest.mark.asyncio
@pytest.mark.skipif(
    platform.system() == 'Windows',
    reason="aiomqtt doesn't work with Windows ProactorEventLoop"
)
class TestMQTTConnectionAsync:
    """Test MQTT connections using async client."""

    async def test_admin_connect_async(self, mqtt_broker_host, mqtt_broker_port, admin_credentials):
        """Test admin can connect using async MQTT client."""
        import aiomqtt

        try:
            async with aiomqtt.Client(
                hostname=mqtt_broker_host,
                port=mqtt_broker_port,
                username=admin_credentials["username"],
                password=admin_credentials["password"],
            ) as client:
                # If we get here, connection was successful
                assert True, "Admin connected successfully via async client"

        except Exception as e:
            pytest.fail(f"Admin connection failed: {e}")
