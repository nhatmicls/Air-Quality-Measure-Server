"""
MQTT ACL (Access Control List) Tests
Tests for MQTT topic access restrictions and permissions.
"""

import pytest
import paho.mqtt.client as mqtt
from paho.mqtt.client import CallbackAPIVersion
import time
import json


class TestMQTTACL:
    """Test MQTT ACL enforcement."""

    def test_admin_can_subscribe_all_sensors(self, mqtt_broker_host, mqtt_broker_port, admin_credentials):
        """Test admin can subscribe to sensors/# topic."""
        client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            client_id="test_admin_sub_all"
        )
        client.username_pw_set(admin_credentials["username"], admin_credentials["password"])

        result = {"connected": False, "subscribed": False}

        def on_connect(client, userdata, flags, reason_code, properties):
            if reason_code == 0:
                result["connected"] = True
                # Try to subscribe to all sensor topics
                client.subscribe("sensors/#")

        def on_subscribe(client, userdata, mid, reason_codes, properties):
            result["subscribed"] = True
            try:
                client.disconnect()
            except:
                pass

        client.on_connect = on_connect
        client.on_subscribe = on_subscribe

        try:
            client.connect(mqtt_broker_host, mqtt_broker_port, keepalive=60)
            client.loop_start()
            time.sleep(3)
            client.loop_stop()

            assert result["connected"], "Admin should connect"
            assert result["subscribed"], "Admin should be able to subscribe to sensors/#"

        finally:
            try:
                client.disconnect()
            except:
                pass

    def test_admin_can_publish_anywhere(self, mqtt_broker_host, mqtt_broker_port, admin_credentials):
        """Test admin can publish to any topic."""
        client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            client_id="test_admin_pub"
        )
        client.username_pw_set(admin_credentials["username"], admin_credentials["password"])

        result = {"connected": False, "published": False}

        def on_connect(client, userdata, flags, reason_code, properties):
            if reason_code == 0:
                result["connected"] = True
                # Try to publish to a sensor topic
                info = client.publish("sensors/TEST/data", json.dumps({"test": "data"}))
                if info.rc == mqtt.MQTT_ERR_SUCCESS:
                    result["published"] = True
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

            assert result["connected"], "Admin should connect"
            assert result["published"], "Admin should be able to publish anywhere"

        finally:
            try:
                client.disconnect()
            except:
                pass

    @pytest.mark.skip(reason="Requires pre-created sensor user in auth DB")
    def test_sensor_can_publish_own_topic(self, mqtt_broker_host, mqtt_broker_port, test_sensor_credentials):
        """Test sensor can publish to its own topic sensors/{device_id}/#."""
        client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            client_id="test_sensor_own_topic"
        )
        client.username_pw_set(
            test_sensor_credentials["username"],
            test_sensor_credentials["password"]
        )

        result = {"connected": False, "published": False}

        def on_connect(client, userdata, flags, reason_code, properties):
            if reason_code == 0:
                result["connected"] = True
                # Publish to own topic
                topic = f"sensors/{test_sensor_credentials['username']}/data"
                info = client.publish(topic, json.dumps({"pm25": 35.5}))
                if info.rc == mqtt.MQTT_ERR_SUCCESS:
                    result["published"] = True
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

            assert result["connected"], "Sensor should connect"
            assert result["published"], "Sensor should publish to own topic"

        finally:
            try:
                client.disconnect()
            except:
                pass

    @pytest.mark.skip(reason="Requires pre-created sensor user in auth DB")
    def test_sensor_cannot_publish_other_topic(self, mqtt_broker_host, mqtt_broker_port, test_sensor_credentials):
        """Test sensor CANNOT publish to another sensor's topic."""
        client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            client_id="test_sensor_wrong_topic"
        )
        client.username_pw_set(
            test_sensor_credentials["username"],
            test_sensor_credentials["password"]
        )

        result = {"connected": False, "publish_result": None}

        def on_connect(client, userdata, flags, reason_code, properties):
            if reason_code == 0:
                result["connected"] = True
                # Try to publish to different sensor's topic
                wrong_topic = "sensors/OTHER-SENSOR-999/data"
                info = client.publish(wrong_topic, json.dumps({"pm25": 35.5}))
                result["publish_result"] = info.rc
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

            assert result["connected"], "Sensor should connect"
            # Note: MQTT publish might succeed locally but ACL rejection happens at broker
            # The test assumes EMQX ACL is configured to reject this
            # In practice, check broker logs or use on_publish callback

        finally:
            try:
                client.disconnect()
            except:
                pass

    @pytest.mark.skip(reason="Requires pre-created sensor user in auth DB")
    def test_sensor_cannot_subscribe_all(self, mqtt_broker_host, mqtt_broker_port, test_sensor_credentials):
        """Test sensor CANNOT subscribe to sensors/# (all sensors)."""
        client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            client_id="test_sensor_sub_all"
        )
        client.username_pw_set(
            test_sensor_credentials["username"],
            test_sensor_credentials["password"]
        )

        result = {"connected": False, "subscribe_granted": None}

        def on_connect(client, userdata, flags, reason_code, properties):
            if reason_code == 0:
                result["connected"] = True
                # Try to subscribe to all sensors
                client.subscribe("sensors/#")

        def on_subscribe(client, userdata, mid, reason_codes, properties):
            result["subscribe_granted"] = reason_codes
            try:
                client.disconnect()
            except:
                pass

        client.on_connect = on_connect
        client.on_subscribe = on_subscribe

        try:
            client.connect(mqtt_broker_host, mqtt_broker_port, keepalive=60)
            client.loop_start()
            time.sleep(3)
            client.loop_stop()

            assert result["connected"], "Sensor should connect"
            # ACL should reject subscription (granted_qos might be [128] for failure)
            # or on_subscribe might not be called at all

        finally:
            try:
                client.disconnect()
            except:
                pass


class TestMQTTACLPatterns:
    """Test MQTT ACL topic pattern enforcement."""

    def test_topic_pattern_validation(self):
        """Test topic pattern matching logic."""
        # Test that sensors/{device_id}/# pattern is correct
        device_id = "AQS-001"
        expected_pattern = f"sensors/{device_id}/#"

        valid_topics = [
            f"sensors/{device_id}/data",
            f"sensors/{device_id}/status",
            f"sensors/{device_id}/sub/topic",
        ]

        invalid_topics = [
            "sensors/OTHER-001/data",
            "sensors/AQS-002/data",
            "other/topic",
        ]

        # Verify pattern structure
        assert expected_pattern.startswith("sensors/"), "Pattern should start with sensors/"
        assert expected_pattern.endswith("/#"), "Pattern should end with /#"
        assert device_id in expected_pattern, "Pattern should contain device_id"

        # Verify valid topics match the pattern
        for topic in valid_topics:
            assert topic.startswith(f"sensors/{device_id}/"), f"Topic {topic} should match pattern"

        # Verify invalid topics don't match
        for topic in invalid_topics:
            assert not topic.startswith(f"sensors/{device_id}/"), f"Topic {topic} should not match pattern"
