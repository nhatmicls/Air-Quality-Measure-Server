"""
Air Quality Monitoring — Test Script

Usage:
    python test/test.py

Actions:
    1. Send a data           — Publish 1 sensor reading via MQTT
    2. Send multiple data    — Publish N sensor readings via MQTT
    3. Register device       — POST /api/v1/sensors/register
    4. Send data via API     — POST sensor reading to API endpoint
    5. Test MQTT connect     — Verify MQTT broker connectivity
    6. Test ACL              — Verify ACL rules (auto-creates test users)
    7. Test API              — Verify backend API is reachable
"""

import os
import sys
import json
import time
import random
import base64
import urllib.request
import urllib.error
from datetime import datetime, timezone

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

# Resolve paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_FILE = os.path.join(SCRIPT_DIR, ".env.test")

# Ensure test/ is in sys.path
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import paho.mqtt.client as mqtt

console = Console()

CONN_CODES = {
    0: "Connected successfully",
    1: "Incorrect protocol version",
    2: "Invalid client identifier",
    3: "Server unavailable",
    4: "Bad username or password",
    5: "Not authorized",
}


# ============================================================
# Config — always reloads from .env.test
# ============================================================
def load_config() -> dict:
    """Reload .env.test from disk every time (picks up edits)."""
    # Clear cached env vars so dotenv re-reads the file
    for key in [
        "MQTT_BROKER_HOST", "MQTT_BROKER_PORT", "MQTT_ADMIN_USER", "MQTT_ADMIN_PASS",
        "EMQX_API_URL", "EMQX_API_KEY", "EMQX_API_SECRET",
        "EMQX_AUTH_DB_HOST", "EMQX_AUTH_DB_PORT", "EMQX_AUTH_DB_NAME",
        "EMQX_AUTH_DB_USER", "EMQX_AUTH_DB_PASS",
        "API_BASE_URL", "TEST_DEVICE_ID", "TEST_DEVICE_UUID", "TEST_SENSOR_INTERVAL",
    ]:
        os.environ.pop(key, None)

    load_dotenv(ENV_FILE, override=True)

    return {
        "MQTT_BROKER_HOST": os.getenv("MQTT_BROKER_HOST", "localhost"),
        "MQTT_BROKER_PORT": int(os.getenv("MQTT_BROKER_PORT", "1883")),
        "MQTT_ADMIN_USER": os.getenv("MQTT_ADMIN_USER", "admin"),
        "MQTT_ADMIN_PASS": os.getenv("MQTT_ADMIN_PASS", "admin123"),
        "EMQX_API_URL": os.getenv("EMQX_API_URL", "http://localhost:18083/api/v5"),
        "EMQX_API_KEY": os.getenv("EMQX_API_KEY", ""),
        "EMQX_API_SECRET": os.getenv("EMQX_API_SECRET", ""),
        "EMQX_AUTH_DB_HOST": os.getenv("EMQX_AUTH_DB_HOST", "localhost"),
        "EMQX_AUTH_DB_PORT": os.getenv("EMQX_AUTH_DB_PORT", "5433"),
        "EMQX_AUTH_DB_NAME": os.getenv("EMQX_AUTH_DB_NAME", "emqx_auth"),
        "EMQX_AUTH_DB_USER": os.getenv("EMQX_AUTH_DB_USER", "emqx_auth"),
        "EMQX_AUTH_DB_PASS": os.getenv("EMQX_AUTH_DB_PASS", "emqx_auth_pass_123"),
        "API_BASE_URL": os.getenv("API_BASE_URL", "http://localhost:8000/api/v1"),
        "TEST_DEVICE_ID": os.getenv("TEST_DEVICE_ID", "TEST00001"),
        "TEST_DEVICE_UUID": os.getenv("TEST_DEVICE_UUID", ""),
        "TEST_SENSOR_INTERVAL": int(os.getenv("TEST_SENSOR_INTERVAL", "5")),
    }


# ============================================================
# Helpers
# ============================================================
def update_env_file(key: str, value: str):
    """Update a key in .env.test. Replaces existing line or appends."""
    lines = []
    found = False

    if os.path.exists(ENV_FILE):
        with open(ENV_FILE, "r") as f:
            lines = f.readlines()

    with open(ENV_FILE, "w") as f:
        for line in lines:
            if line.strip().startswith(f"{key}="):
                f.write(f"{key}={value}\n")
                found = True
            else:
                f.write(line)
        if not found:
            f.write(f"{key}={value}\n")


def generate_payload(device_uuid: str, device_id: str) -> dict:
    """Generate a realistic air quality sensor payload (SensorReadingData schema)."""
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


def mqtt_connect(host: str, port: int, username: str, password: str) -> tuple:
    """Connect to EMQX. Returns (client, rc). Client is None on failure."""
    client = mqtt.Client(client_id=f"test-{username}-{int(time.time())}")
    client.username_pw_set(username, password)

    conn_result = {"rc": -1}

    def on_connect(c, ud, flags, rc):
        conn_result["rc"] = rc

    client.on_connect = on_connect

    try:
        client.connect(host, port, keepalive=60)
        client.loop_start()

        deadline = time.time() + 5
        while time.time() < deadline and conn_result["rc"] == -1:
            time.sleep(0.1)

        rc = conn_result["rc"]
        if rc != 0:
            console.print(f"  [red]Connection failed:[/red] {CONN_CODES.get(rc, f'rc={rc}')}")
            client.loop_stop()
            return None, rc

        console.print(f"  [green]Connected[/green] to {host}:{port} as {username}")
        return client, rc

    except Exception as e:
        console.print(f"  [red]Connection error:[/red] {e}")
        return None, -1


def http_request(method: str, url: str, body: dict = None, headers: dict = None) -> tuple:
    """Make HTTP request. Returns (status, response_dict)."""
    data = json.dumps(body).encode() if body else None
    hdrs = {"Content-Type": "application/json"}
    if headers:
        hdrs.update(headers)

    req = urllib.request.Request(url, data=data, method=method, headers=hdrs)

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        body_text = e.read().decode() if e.fp else ""
        try:
            return e.code, json.loads(body_text)
        except json.JSONDecodeError:
            return e.code, {"error": body_text}
    except urllib.error.URLError as e:
        return 0, {"error": str(e.reason)}
    except Exception as e:
        return 0, {"error": str(e)}


def emqx_api(config: dict, method: str, path: str, body: dict = None) -> tuple:
    """Make EMQX REST API request with API Key basic auth."""
    url = f"{config['EMQX_API_URL']}{path}"
    creds = f"{config['EMQX_API_KEY']}:{config['EMQX_API_SECRET']}"
    auth = base64.b64encode(creds.encode()).decode()
    return http_request(method, url, body, {"Authorization": f"Basic {auth}"})


# ============================================================
# Action 1: Send a single data reading via MQTT
# ============================================================
def action_send_single(config: dict):
    console.print(Panel("[bold]1. Send a data (MQTT)[/bold]", border_style="cyan"))

    device_id = config["TEST_DEVICE_ID"]
    device_uuid = config["TEST_DEVICE_UUID"]

    if not device_uuid:
        console.print("  [yellow]TEST_DEVICE_UUID is empty in .env.test[/yellow]")
        console.print("  [yellow]Run action 3 (Register device) first to get a UUID[/yellow]")
        return

    client, rc = mqtt_connect(config["MQTT_BROKER_HOST"], config["MQTT_BROKER_PORT"], device_uuid, device_uuid)
    if not client:
        return

    topic = f"sensors/{device_uuid}/data"
    try:
        payload = generate_payload(device_uuid, device_id)
        info = client.publish(topic, json.dumps(payload), qos=1)
        info.wait_for_publish(timeout=5)

        console.print(f"  [green]Published[/green] to [cyan]{topic}[/cyan]")
        console.print(json.dumps(payload, indent=2))
    except Exception as e:
        console.print(f"  [red]Publish error:[/red] {e}")
    finally:
        client.loop_stop()
        client.disconnect()


# ============================================================
# Action 2: Send multiple data readings via MQTT
# ============================================================
def action_send_multiple(config: dict):
    console.print(Panel("[bold]2. Send multiple data (MQTT)[/bold]", border_style="cyan"))

    device_id = config["TEST_DEVICE_ID"]
    device_uuid = config["TEST_DEVICE_UUID"]

    if not device_uuid:
        console.print("  [yellow]TEST_DEVICE_UUID is empty in .env.test[/yellow]")
        console.print("  [yellow]Run action 3 (Register device) first to get a UUID[/yellow]")
        return

    try:
        count = int(input("  How many messages? [5]: ").strip() or "5")
        interval = float(input("  Interval in seconds? [5]: ").strip() or "5")
    except ValueError:
        console.print("  [red]Invalid input, using defaults[/red]")
        count, interval = 5, 5.0

    client, rc = mqtt_connect(config["MQTT_BROKER_HOST"], config["MQTT_BROKER_PORT"], device_uuid, device_uuid)
    if not client:
        return

    topic = f"sensors/{device_uuid}/data"
    console.print(f"  Sending {count} messages to [cyan]{topic}[/cyan] every {interval}s\n")

    try:
        for i in range(count):
            payload = generate_payload(device_uuid, device_id)
            info = client.publish(topic, json.dumps(payload), qos=1)
            info.wait_for_publish(timeout=5)

            d = payload["data"]
            console.print(
                f"  [{i+1}/{count}] "
                f"PM2.5: {d['pm25']:>6.1f} µg/m³ | "
                f"Temp: {d['temperature']:>5.1f}°C | "
                f"Humidity: {d['humidity']:>5.1f}%"
            )
            if i < count - 1:
                time.sleep(interval)

        console.print(f"\n  [green]Done![/green] {count} messages sent")
    except KeyboardInterrupt:
        console.print(f"\n  [yellow]Stopped[/yellow] by user")
    except Exception as e:
        console.print(f"  [red]Error:[/red] {e}")
    finally:
        client.loop_stop()
        client.disconnect()


# ============================================================
# Action 3: Register device via API
# ============================================================
def action_register_device(config: dict):
    console.print(Panel("[bold]3. Register device (API)[/bold]", border_style="cyan"))

    api_url = config["API_BASE_URL"]
    device_id = config["TEST_DEVICE_ID"]
    url = f"{api_url}/sensors/register"

    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "timezone": "+0700",
        "device_uuid": "",
        "device_id": device_id,
        "api_version": "1.0",
    }

    console.print(f"  POST {url}")
    console.print(f"  Device ID: {device_id}")

    http_status, resp = http_request("POST", url, payload)

    if http_status == 0:
        console.print(f"\n  [red]Connection error:[/red] {resp.get('error')}")
        console.print(f"  Is the backend running at {api_url}?")
        return

    if http_status == 429:
        console.print(f"\n  [yellow]Rate limited:[/yellow] {resp.get('detail', 'Try again later')}")
        return

    # API returns 202 for all registration responses
    console.print(f"\n  [green]Response ({http_status}):[/green]")
    console.print(json.dumps(resp, indent=2))

    # Check response body for status/uuid regardless of HTTP code
    resp_status = resp.get("status", "")
    uuid = resp.get("device_uuid", "")

    if resp_status == "approved" and uuid:
        update_env_file("TEST_DEVICE_UUID", uuid)
        console.print(f"\n  [green]Device approved! Saved TEST_DEVICE_UUID={uuid} to .env.test[/green]")
    elif resp_status == "pending":
        request_id = resp.get("request_id", "?")
        console.print(f"\n  [yellow]Status: PENDING (request_id={request_id})[/yellow]")
        console.print(f"  [yellow]Admin must approve this device first.[/yellow]")
        console.print(f"  [yellow]After approval, run this action again to get the UUID.[/yellow]")
    elif uuid:
        # Fallback: UUID present but unexpected status
        update_env_file("TEST_DEVICE_UUID", uuid)
        console.print(f"\n  [green]Saved TEST_DEVICE_UUID={uuid} to .env.test[/green]")
    else:
        console.print(f"\n  [yellow]No UUID in response (status: {resp_status})[/yellow]")


# ============================================================
# Action 4: Send random data via API
# ============================================================
def action_send_data_api(config: dict):
    console.print(Panel("[bold]4. Send data via API[/bold]", border_style="cyan"))

    api_url = config["API_BASE_URL"]
    device_id = config["TEST_DEVICE_ID"]
    device_uuid = config["TEST_DEVICE_UUID"]

    if not device_uuid:
        console.print("  [yellow]TEST_DEVICE_UUID is empty in .env.test[/yellow]")
        console.print("  [yellow]Run action 3 (Register device) first to get a UUID[/yellow]")
        return

    url = f"{api_url}/sensors/data"
    payload = generate_payload(device_uuid, device_id)

    console.print(f"  POST {url}")
    console.print(f"  Device: {device_id}")

    status, resp = http_request("POST", url, payload)

    if status in (200, 201):
        console.print(f"\n  [green]Response ({status}):[/green]")
        console.print(json.dumps(resp, indent=2))
    elif status == 0:
        console.print(f"\n  [red]Connection error:[/red] {resp.get('error')}")
        console.print(f"  Is the backend running at {api_url}?")
    else:
        console.print(f"\n  [red]Error ({status}):[/red]")
        console.print(json.dumps(resp, indent=2))

    console.print(f"\n  Payload sent:")
    console.print(json.dumps(payload, indent=2))


# ============================================================
# Action 5: Test MQTT connect
# ============================================================
def action_test_mqtt(config: dict):
    console.print(Panel("[bold]5. Test MQTT connect[/bold]", border_style="cyan"))

    host = config["MQTT_BROKER_HOST"]
    port = config["MQTT_BROKER_PORT"]

    # Test 1: Admin connect
    console.print(f"  Testing admin connect ({config['MQTT_ADMIN_USER']})...")
    client, rc = mqtt_connect(host, port, config["MQTT_ADMIN_USER"], config["MQTT_ADMIN_PASS"])
    if client:
        client.loop_stop()
        client.disconnect()
        console.print(f"  [green]PASS[/green] Admin connect\n")
    else:
        console.print(f"  [red]FAIL[/red] Admin connect\n")

    # Test 2: Device connect (if UUID is set)
    device_id = config["TEST_DEVICE_ID"]
    device_uuid = config["TEST_DEVICE_UUID"]

    if device_uuid:
        console.print(f"  Testing device connect ({device_uuid[:16]}...)...")
        client, rc = mqtt_connect(host, port, device_uuid, device_uuid)
        if client:
            client.loop_stop()
            client.disconnect()
            console.print(f"  [green]PASS[/green] Device connect\n")
        else:
            console.print(f"  [red]FAIL[/red] Device connect\n")
    else:
        console.print(f"  [yellow]SKIP[/yellow] Device connect (TEST_DEVICE_UUID is empty)\n")

    # Test 3: Bad credentials should fail
    console.print(f"  Testing bad credentials (should fail)...")
    client, rc = mqtt_connect(host, port, "fake-user", "fake-pass")
    if client:
        client.loop_stop()
        client.disconnect()
        console.print(f"  [red]FAIL[/red] Bad credentials were accepted (anonymous may be enabled)\n")
    else:
        console.print(f"  [green]PASS[/green] Bad credentials correctly rejected\n")


# ============================================================
# Action 6: Test ACL
# ============================================================
def action_test_acl(config: dict):
    console.print(Panel("[bold]6. Test ACL[/bold]", border_style="cyan"))

    # Import and run the ACL test module
    from mqtt_test_module.test_acl_enforcement import run as run_acl

    acl_config = {
        "MQTT_BROKER_HOST": config["MQTT_BROKER_HOST"],
        "MQTT_BROKER_PORT": config["MQTT_BROKER_PORT"],
        "MQTT_ADMIN_USER": config["MQTT_ADMIN_USER"],
        "MQTT_ADMIN_PASS": config["MQTT_ADMIN_PASS"],
        "EMQX_AUTH_DB_HOST": config["EMQX_AUTH_DB_HOST"],
        "EMQX_AUTH_DB_PORT": config["EMQX_AUTH_DB_PORT"],
        "EMQX_AUTH_DB_NAME": config["EMQX_AUTH_DB_NAME"],
        "EMQX_AUTH_DB_USER": config["EMQX_AUTH_DB_USER"],
        "EMQX_AUTH_DB_PASS": config["EMQX_AUTH_DB_PASS"],
    }

    results = run_acl(acl_config)

    if results:
        table = Table(title="ACL Test Results")
        table.add_column("Test", style="cyan")
        table.add_column("Status", justify="center")
        table.add_column("Detail")

        for r in results:
            status = "[green]PASS[/green]" if r["passed"] else "[red]FAIL[/red]"
            table.add_row(r["name"], status, r["detail"])

        console.print(table)


# ============================================================
# Action 7: Test API
# ============================================================
def action_test_api(config: dict):
    console.print(Panel("[bold]7. Test API[/bold]", border_style="cyan"))

    api_url = config["API_BASE_URL"]

    # Test 1: Health/root endpoint
    console.print(f"  Testing API root...")
    status, resp = http_request("GET", f"{api_url}/")
    if status in (200, 404):
        console.print(f"  [green]PASS[/green] API reachable (status={status})")
    elif status == 0:
        console.print(f"  [red]FAIL[/red] API not reachable: {resp.get('error')}")
        console.print(f"  Is the backend running at {api_url}?")
        return
    else:
        console.print(f"  [yellow]WARN[/yellow] API returned status={status}")

    # Test 2: Docs endpoint
    console.print(f"  Testing API docs...")
    docs_url = api_url.replace("/api/v1", "/docs")
    status, resp = http_request("GET", docs_url)
    if status == 200:
        console.print(f"  [green]PASS[/green] Swagger docs available at {docs_url}")
    else:
        console.print(f"  [yellow]WARN[/yellow] Docs returned status={status}")

    # Test 3: Sensors endpoint
    console.print(f"  Testing GET /sensors...")
    status, resp = http_request("GET", f"{api_url}/sensors")
    if status == 200:
        count = len(resp) if isinstance(resp, list) else resp.get("count", "?")
        console.print(f"  [green]PASS[/green] /sensors returned {count} sensors")
    elif status == 0:
        console.print(f"  [red]FAIL[/red] /sensors not reachable")
    else:
        console.print(f"  [yellow]INFO[/yellow] /sensors returned status={status}")


# ============================================================
# Main menu
# ============================================================
ACTIONS = {
    "1": ("Send a data (MQTT)", action_send_single),
    "2": ("Send multiple data (MQTT)", action_send_multiple),
    "3": ("Register device (API)", action_register_device),
    "4": ("Send data via API", action_send_data_api),
    "5": ("Test MQTT connect", action_test_mqtt),
    "6": ("Test ACL", action_test_acl),
    "7": ("Test API", action_test_api),
}


def main():
    console.print(Panel.fit(
        "[bold cyan]Air Quality Monitoring — Test Script[/bold cyan]",
        border_style="cyan",
    ))

    while True:
        # Reload config from .env.test every loop iteration
        config = load_config()

        uuid_display = config["TEST_DEVICE_UUID"][:16] + "..." if config["TEST_DEVICE_UUID"] else "[red]not set[/red]"
        console.print(f"  MQTT:      {config['MQTT_BROKER_HOST']}:{config['MQTT_BROKER_PORT']}")
        console.print(f"  API:       {config['API_BASE_URL']}")
        console.print(f"  Device ID: {config['TEST_DEVICE_ID']}")
        console.print(f"  UUID:      {uuid_display}")
        console.print()

        console.print("[bold]Select action:[/bold]")
        for key, (label, _) in ACTIONS.items():
            console.print(f"  {key}. {label}")
        console.print(f"  q. Quit")
        console.print()

        choice = input("  > ").strip().lower()

        if choice == "q":
            console.print("  Bye!")
            break
        elif choice in ACTIONS:
            console.print()
            ACTIONS[choice][1](config)
            console.print()
        else:
            console.print("  [yellow]Invalid choice[/yellow]\n")


if __name__ == "__main__":
    main()
