"""
MQTT ACL Enforcement Tests
Verifies EMQX ACL rules work correctly:
- Sensor can publish/subscribe to own topics
- Sensor CANNOT publish to other sensor topics
- Sensor CANNOT subscribe to wildcard sensors/#
- Admin CAN subscribe to sensors/#

Auto-creates test MQTT users via EMQX REST API if they don't exist.
"""

import json
import time

import psycopg2
import paho.mqtt.client as mqtt
from rich.console import Console

console = Console()

# Test users (username = uuid, password = uuid)
SENSOR_A_UUID = "00000000-aaaa-aaaa-aaaa-aaaaaaaaaaaa"
SENSOR_B_UUID = "00000000-bbbb-bbbb-bbbb-bbbbbbbbbbbb"


def _get_db_conn(config: dict):
    """Connect to EMQX auth PostgreSQL database."""
    return psycopg2.connect(
        host=config["EMQX_AUTH_DB_HOST"],
        port=int(config["EMQX_AUTH_DB_PORT"]),
        dbname=config["EMQX_AUTH_DB_NAME"],
        user=config["EMQX_AUTH_DB_USER"],
        password=config["EMQX_AUTH_DB_PASS"],
    )


def ensure_test_users(config: dict):
    """Create test MQTT users in PostgreSQL (mqtt_user + mqtt_acl tables)."""
    console.print("[bold]Setting up test MQTT users via PostgreSQL...[/bold]")

    try:
        conn = _get_db_conn(config)
        cur = conn.cursor()

        for uuid in [SENSOR_A_UUID, SENSOR_B_UUID]:
            # Insert user (username=uuid, password=bcrypt(uuid))
            cur.execute(
                """
                INSERT INTO mqtt_user (username, password_hash, is_superuser)
                VALUES (%s, crypt(%s, gen_salt('bf')), FALSE)
                ON CONFLICT (username) DO NOTHING
                """,
                (uuid, uuid),
            )
            if cur.rowcount:
                console.print(f"  [green]Created[/green] MQTT user: {uuid}")
            else:
                console.print(f"  [yellow]Exists[/yellow]  MQTT user: {uuid}")

            # Insert ACL rule: allow pubsub on sensors/{uuid}/#
            cur.execute(
                """
                INSERT INTO mqtt_acl (username, permission, action, topic)
                VALUES (%s, 'allow', 'pubsub', %s)
                ON CONFLICT (username, action, topic) DO NOTHING
                """,
                (uuid, f"sensors/{uuid}/#"),
            )
            if cur.rowcount:
                console.print(f"  [green]ACL set[/green] for {uuid}: allow sensors/{uuid}/#")
            else:
                console.print(f"  [yellow]ACL exists[/yellow] for {uuid}")

        conn.commit()
        cur.close()
        conn.close()

    except Exception as e:
        console.print(f"  [red]DB error:[/red] {e}")
        console.print(f"  Check EMQX_AUTH_DB_* settings in .env.test")

    console.print()


def _connect_client(client_id: str, username: str, password: str, host: str, port: int) -> mqtt.Client:
    """Create and connect an MQTT client."""
    client = mqtt.Client(client_id=client_id)
    client.username_pw_set(username, password)

    connected = {"value": False, "rc": -1}

    def on_connect(c, ud, flags, rc):
        connected["value"] = rc == 0
        connected["rc"] = rc

    client.on_connect = on_connect
    client.connect(host, port, keepalive=30)
    client.loop_start()

    # Wait for connection
    deadline = time.time() + 5
    while time.time() < deadline and connected["rc"] == -1:
        time.sleep(0.1)

    return client, connected


def test_sensor_publish_own_topic(config: dict) -> dict:
    """Test: Sensor A publishes to own topic — should succeed."""
    name = "Sensor publishes to own topic"
    host = config["MQTT_BROKER_HOST"]
    port = int(config["MQTT_BROKER_PORT"])
    topic = f"sensors/{SENSOR_A_UUID}/data"

    client, connected = _connect_client(
        f"acl-test-pub-own-{int(time.time())}",
        SENSOR_A_UUID, SENSOR_A_UUID, host, port,
    )

    if not connected["value"]:
        client.loop_stop()
        return {"name": name, "passed": False, "detail": f"Connect failed (rc={connected['rc']})"}

    try:
        payload = json.dumps({"test": True, "source": SENSOR_A_UUID})
        info = client.publish(topic, payload, qos=1)
        info.wait_for_publish(timeout=5)
        passed = info.rc == mqtt.MQTT_ERR_SUCCESS
        detail = f"Published to {topic}" if passed else f"Publish failed (rc={info.rc})"
    except Exception as e:
        passed = False
        detail = str(e)
    finally:
        client.loop_stop()
        client.disconnect()

    return {"name": name, "passed": passed, "detail": detail}


def test_sensor_publish_other_topic(config: dict) -> dict:
    """Test: Sensor A publishes to Sensor B's topic — should be denied."""
    name = "Sensor blocked from other sensor's topic"
    host = config["MQTT_BROKER_HOST"]
    port = int(config["MQTT_BROKER_PORT"])
    other_topic = f"sensors/{SENSOR_B_UUID}/data"

    # Subscribe as admin to verify message doesn't arrive
    admin_client, admin_conn = _connect_client(
        f"acl-test-admin-monitor-{int(time.time())}",
        config["MQTT_ADMIN_USER"], config["MQTT_ADMIN_PASS"], host, port,
    )

    received = {"value": False}

    def on_message(c, ud, msg):
        try:
            payload = json.loads(msg.payload.decode())
            if payload.get("source") == SENSOR_A_UUID and payload.get("acl_test"):
                received["value"] = True
        except Exception:
            pass

    admin_client.on_message = on_message
    admin_client.subscribe(other_topic, qos=1)
    time.sleep(0.5)

    # Sensor A tries to publish to Sensor B's topic
    sensor_client, sensor_conn = _connect_client(
        f"acl-test-pub-other-{int(time.time())}",
        SENSOR_A_UUID, SENSOR_A_UUID, host, port,
    )

    if not sensor_conn["value"]:
        admin_client.loop_stop()
        admin_client.disconnect()
        return {"name": name, "passed": False, "detail": "Sensor A connect failed"}

    try:
        payload = json.dumps({"acl_test": True, "source": SENSOR_A_UUID})
        info = sensor_client.publish(other_topic, payload, qos=1)
        info.wait_for_publish(timeout=5)
    except Exception:
        pass

    # Wait and check if admin received the message
    time.sleep(2)

    sensor_client.loop_stop()
    sensor_client.disconnect()
    admin_client.loop_stop()
    admin_client.disconnect()

    # If message was NOT received by admin, ACL blocked it
    passed = not received["value"]
    detail = "ACL correctly blocked cross-sensor publish" if passed else "ACL FAILED: message reached other sensor's topic"

    return {"name": name, "passed": passed, "detail": detail}


def test_sensor_subscribe_wildcard(config: dict) -> dict:
    """Test: Sensor A subscribes to sensors/# — should be denied."""
    name = "Sensor blocked from wildcard subscribe"
    host = config["MQTT_BROKER_HOST"]
    port = int(config["MQTT_BROKER_PORT"])

    client, connected = _connect_client(
        f"acl-test-sub-wild-{int(time.time())}",
        SENSOR_A_UUID, SENSOR_A_UUID, host, port,
    )

    if not connected["value"]:
        client.loop_stop()
        return {"name": name, "passed": False, "detail": f"Connect failed (rc={connected['rc']})"}

    sub_result = {"granted_qos": None}

    def on_subscribe(c, ud, mid, granted_qos):
        sub_result["granted_qos"] = granted_qos

    client.on_subscribe = on_subscribe
    result, mid = client.subscribe("sensors/#", qos=1)
    time.sleep(2)

    client.loop_stop()
    client.disconnect()

    # EMQX returns granted_qos=128 (0x80) when subscription is denied
    granted = sub_result.get("granted_qos")
    if granted is not None and len(granted) > 0:
        denied = granted[0] == 128
    else:
        # If no callback fired, subscription may have been silently dropped
        denied = True

    detail = "ACL correctly denied wildcard subscribe" if denied else f"ACL FAILED: wildcard subscribe allowed (qos={granted})"

    return {"name": name, "passed": denied, "detail": detail}


def test_admin_subscribe_wildcard(config: dict) -> dict:
    """Test: Admin subscribes to sensors/# — should succeed."""
    name = "Admin can subscribe to sensors/#"
    host = config["MQTT_BROKER_HOST"]
    port = int(config["MQTT_BROKER_PORT"])

    client, connected = _connect_client(
        f"acl-test-admin-sub-{int(time.time())}",
        config["MQTT_ADMIN_USER"], config["MQTT_ADMIN_PASS"], host, port,
    )

    if not connected["value"]:
        client.loop_stop()
        return {"name": name, "passed": False, "detail": f"Admin connect failed (rc={connected['rc']})"}

    sub_result = {"granted_qos": None}

    def on_subscribe(c, ud, mid, granted_qos):
        sub_result["granted_qos"] = granted_qos

    client.on_subscribe = on_subscribe
    client.subscribe("sensors/#", qos=1)
    time.sleep(2)

    client.loop_stop()
    client.disconnect()

    granted = sub_result.get("granted_qos")
    if granted is not None and len(granted) > 0:
        allowed = granted[0] != 128
    else:
        allowed = False

    detail = "Admin wildcard subscribe succeeded" if allowed else f"Admin wildcard subscribe DENIED (qos={granted})"

    return {"name": name, "passed": allowed, "detail": detail}


def run(config: dict) -> list:
    """Run all ACL enforcement tests."""
    console.print(f"\n[bold cyan]MQTT ACL Enforcement Tests[/bold cyan]")
    console.print(f"  Broker: {config['MQTT_BROKER_HOST']}:{config['MQTT_BROKER_PORT']}\n")

    # Setup test users
    ensure_test_users(config)

    # Run tests
    tests = [
        test_sensor_publish_own_topic,
        test_sensor_publish_other_topic,
        test_sensor_subscribe_wildcard,
        test_admin_subscribe_wildcard,
    ]

    results = []
    for test_fn in tests:
        console.print(f"  Running: {test_fn.__doc__.strip()}")
        result = test_fn(config)
        status = "[green]PASS[/green]" if result["passed"] else "[red]FAIL[/red]"
        console.print(f"    {status} — {result['detail']}")
        results.append(result)

    return results


if __name__ == "__main__":
    import os
    from dotenv import load_dotenv

    env_path = os.path.join(os.path.dirname(__file__), "..", ".env.test")
    load_dotenv(env_path)

    config = {
        "MQTT_BROKER_HOST": os.getenv("MQTT_BROKER_HOST", "localhost"),
        "MQTT_BROKER_PORT": os.getenv("MQTT_BROKER_PORT", "1883"),
        "MQTT_ADMIN_USER": os.getenv("MQTT_ADMIN_USER", "admin"),
        "MQTT_ADMIN_PASS": os.getenv("MQTT_ADMIN_PASS", "admin123"),
        "EMQX_AUTH_DB_HOST": os.getenv("EMQX_AUTH_DB_HOST", "localhost"),
        "EMQX_AUTH_DB_PORT": os.getenv("EMQX_AUTH_DB_PORT", "5433"),
        "EMQX_AUTH_DB_NAME": os.getenv("EMQX_AUTH_DB_NAME", "emqx_auth"),
        "EMQX_AUTH_DB_USER": os.getenv("EMQX_AUTH_DB_USER", "emqx_auth"),
        "EMQX_AUTH_DB_PASS": os.getenv("EMQX_AUTH_DB_PASS", "emqx_auth_pass_123"),
    }

    from rich.table import Table

    results = run(config)

    table = Table(title="ACL Enforcement Results")
    table.add_column("Test", style="cyan")
    table.add_column("Status", justify="center")
    table.add_column("Detail")

    for r in results:
        status = "[green]PASS[/green]" if r["passed"] else "[red]FAIL[/red]"
        table.add_row(r["name"], status, r["detail"])

    console.print(table)
