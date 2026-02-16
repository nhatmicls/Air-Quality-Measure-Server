"""
MQTT Test Configuration
Pytest fixtures for MQTT testing.
"""

import pytest


@pytest.fixture
def mqtt_broker_host():
    """MQTT broker hostname."""
    return "localhost"


@pytest.fixture
def mqtt_broker_port():
    """MQTT broker port."""
    return 1883


@pytest.fixture
def admin_credentials():
    """Admin user credentials."""
    return {
        "username": "admin",
        "password": "admin123"
    }


@pytest.fixture
def test_sensor_credentials():
    """Test sensor user credentials (requires manual creation)."""
    return {
        "username": "TEST-SENSOR-001",
        "password": "test_password_123"
    }


@pytest.fixture
def invalid_credentials():
    """Invalid credentials for negative testing."""
    return {
        "username": "invalid_user",
        "password": "wrong_password"
    }
