"""
MQTT Sensor Publish Simulator
Simulates a sensor device publishing air quality data to EMQX.
Payload matches backend SensorReadingData schema.

Usage:
    python test/mqtt_test_module/test_sensor_publish.py --count 10 --interval 5
"""

import json
import time
import random
import argparse
from datetime import datetime, timezone

import paho.mqtt.client as mqtt
from rich.console import Console
from rich.table import Table

console = Console()


def generate_sensor_data(device_uuid: str, device_id: str) -> dict:
    """Generate realistic randomized air quality sensor payload."""
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "timezone": "+0700",
        "device_uuid": device_uuid,
        "device_id": device_id,
        "api_version": "1.0",
        "data": {
            "pm25": round(random.uniform(5.0, 250.0), 1),
            "pm10": round(random.uniform(10.0, 400.0), 1),
            "pm1": round(random.uniform(2.0, 100.0), 1),
            "temperature": round(random.uniform(18.0, 38.0), 1),
            "humidity": round(random.uniform(30.0, 95.0), 1),
            "pressure": round(random.uniform(990.0, 1030.0), 2),
            "co2": round(random.uniform(350.0, 2000.0), 0),
            "co": round(random.uniform(0.0, 10.0), 2),
            "no2": round(random.uniform(0.0, 200.0), 1),
            "o3": round(random.uniform(0.0, 150.0), 1),
            "so2": round(random.uniform(0.0, 75.0), 1),
            "voc": round(random.uniform(0.0, 500.0), 0),
            "battery_level": round(random.uniform(20.0, 100.0), 1),
            "signal_strength": random.randint(-90, -30),
        },
    }


def on_connect(client, userdata, flags, rc):
    codes = {
        0: "Connected successfully",
        1: "Incorrect protocol version",
        2: "Invalid client identifier",
        3: "Server unavailable",
        4: "Bad username or password",
        5: "Not authorized",
    }
    msg = codes.get(rc, f"Unknown error (rc={rc})")
    if rc == 0:
        console.print(f"  [green]MQTT connected:[/green] {msg}")
    else:
        console.print(f"  [red]MQTT connection failed:[/red] {msg}")


def on_publish(client, userdata, mid):
    pass  # Logged in main loop


def run(config: dict, count: int = 5, interval: float = 5.0) -> list:
    """
    Run sensor publish simulation.

    Args:
        config: Dict with MQTT_BROKER_HOST, MQTT_BROKER_PORT, TEST_DEVICE_ID, TEST_DEVICE_UUID
        count: Number of messages to publish
        interval: Seconds between publishes

    Returns:
        List of test result dicts [{name, passed, detail}]
    """
    results = []
    host = config.get("MQTT_BROKER_HOST", "localhost")
    port = int(config.get("MQTT_BROKER_PORT", 1883))
    device_id = config.get("TEST_DEVICE_ID", "AQS-TEST-001")
    device_uuid = config.get("TEST_DEVICE_UUID", "550e8400-e29b-41d4-a716-446655440000")
    topic = f"sensors/{device_uuid}/data"

    console.print(f"\n[bold cyan]Sensor Publish Simulator[/bold cyan]")
    console.print(f"  Broker:   {host}:{port}")
    console.print(f"  Device:   {device_id}")
    console.print(f"  Topic:    {topic}")
    console.print(f"  Count:    {count}")
    console.print(f"  Interval: {interval}s\n")

    # Connect
    client = mqtt.Client(client_id=f"test-sensor-{device_id}")
    client.username_pw_set(device_uuid, device_uuid)
    client.on_connect = on_connect
    client.on_publish = on_publish

    try:
        client.connect(host, port, keepalive=60)
        client.loop_start()
        time.sleep(1)  # Wait for connection

        if not client.is_connected():
            results.append({
                "name": "MQTT Connect",
                "passed": False,
                "detail": f"Failed to connect to {host}:{port} as {device_id}",
            })
            return results

        results.append({
            "name": "MQTT Connect",
            "passed": True,
            "detail": f"Connected as {device_id}",
        })

        # Publish messages
        published = 0
        for i in range(count):
            payload = generate_sensor_data(device_uuid, device_id)
            msg = json.dumps(payload)
            info = client.publish(topic, msg, qos=1)
            info.wait_for_publish(timeout=5)

            pm25 = payload["data"]["pm25"]
            temp = payload["data"]["temperature"]
            console.print(
                f"  [{i+1}/{count}] Published — "
                f"PM2.5: {pm25} µg/m³, Temp: {temp}°C, "
                f"Topic: {topic}"
            )
            published += 1

            if i < count - 1:
                time.sleep(interval)

        results.append({
            "name": f"Publish {count} messages",
            "passed": published == count,
            "detail": f"{published}/{count} messages published to {topic}",
        })

    except Exception as e:
        results.append({
            "name": "Sensor Publish",
            "passed": False,
            "detail": str(e),
        })
    finally:
        client.loop_stop()
        client.disconnect()

    return results


if __name__ == "__main__":
    import os
    from dotenv import load_dotenv

    # Load config
    env_path = os.path.join(os.path.dirname(__file__), "..", ".env.test")
    load_dotenv(env_path)

    parser = argparse.ArgumentParser(description="MQTT Sensor Publish Simulator")
    parser.add_argument("--count", type=int, default=5, help="Number of messages")
    parser.add_argument("--interval", type=float, default=5.0, help="Seconds between messages")
    args = parser.parse_args()

    config = {
        "MQTT_BROKER_HOST": os.getenv("MQTT_BROKER_HOST", "localhost"),
        "MQTT_BROKER_PORT": os.getenv("MQTT_BROKER_PORT", "1883"),
        "TEST_DEVICE_ID": os.getenv("TEST_DEVICE_ID", "AQS-TEST-001"),
        "TEST_DEVICE_UUID": os.getenv("TEST_DEVICE_UUID", "550e8400-e29b-41d4-a716-446655440000"),
    }

    results = run(config, count=args.count, interval=args.interval)

    # Print summary
    table = Table(title="Sensor Publish Results")
    table.add_column("Test", style="cyan")
    table.add_column("Status", justify="center")
    table.add_column("Detail")

    for r in results:
        status = "[green]PASS[/green]" if r["passed"] else "[red]FAIL[/red]"
        table.add_row(r["name"], status, r["detail"])

    console.print(table)
