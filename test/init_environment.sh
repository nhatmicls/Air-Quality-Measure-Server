#!/bin/bash
# ============================================================================
# Test Environment Setup Script
# Sets up Python venv and installs dependencies for MQTT test scripts
# Works on Linux, macOS, WSL, and Git Bash (Windows)
# ============================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$SCRIPT_DIR/.venv"
REQUIREMENTS="$SCRIPT_DIR/requirements.txt"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

log_info()  { echo -e "${CYAN}[INFO]${NC} $1"; }
log_ok()    { echo -e "${GREEN}[OK]${NC}   $1"; }
log_warn()  { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_fail()  { echo -e "${RED}[FAIL]${NC} $1"; }

echo ""
echo "============================================"
echo "  Air Quality Test Environment Setup"
echo "============================================"
echo ""

# ------------------------------------------
# 1. Detect OS
# ------------------------------------------
OS="unknown"
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macos"
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" || "$OSTYPE" == "win32" ]]; then
    OS="windows"
fi
log_info "Detected OS: $OS"

# ------------------------------------------
# 2. Check Python 3.10+
# ------------------------------------------
PYTHON_CMD=""
# On Windows, python3 usually doesn't exist — check python first
if [[ "$OS" == "windows" ]]; then
    PYTHON_CANDIDATES="python python3"
else
    PYTHON_CANDIDATES="python3 python"
fi

for cmd in $PYTHON_CANDIDATES; do
    if command -v "$cmd" &>/dev/null; then
        version=$("$cmd" -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>/dev/null || echo "")
        major=$("$cmd" -c "import sys; print(sys.version_info.major)" 2>/dev/null || echo "0")
        minor=$("$cmd" -c "import sys; print(sys.version_info.minor)" 2>/dev/null || echo "0")
        if [[ "$major" -ge 3 && "$minor" -ge 10 ]]; then
            PYTHON_CMD="$cmd"
            log_ok "Python $version found ($cmd)"
            break
        else
            log_warn "Found $cmd ($version) but need 3.10+"
        fi
    fi
done

if [[ -z "$PYTHON_CMD" ]]; then
    log_fail "Python 3.10+ is required but not found"
    echo "  Install Python 3.10+ from https://www.python.org/downloads/"
    exit 1
fi

# ------------------------------------------
# 3. Create venv
# ------------------------------------------
if [[ -d "$VENV_DIR" ]]; then
    log_info "Venv already exists at $VENV_DIR"
    read -p "  Recreate? (y/N): " choice
    if [[ "$choice" == "y" || "$choice" == "Y" ]]; then
        rm -rf "$VENV_DIR"
        log_info "Removed old venv"
    else
        log_info "Keeping existing venv"
    fi
fi

if [[ ! -d "$VENV_DIR" ]]; then
    log_info "Creating venv at $VENV_DIR ..."
    "$PYTHON_CMD" -m venv "$VENV_DIR"
    log_ok "Venv created"
fi

# ------------------------------------------
# 4. Activate venv and install deps
# ------------------------------------------
if [[ "$OS" == "windows" ]]; then
    ACTIVATE="$VENV_DIR/Scripts/activate"
else
    ACTIVATE="$VENV_DIR/bin/activate"
fi

source "$ACTIVATE"
log_ok "Venv activated"

log_info "Installing dependencies..."
"$PYTHON_CMD" -m pip install --upgrade pip -q 2>/dev/null || true
"$PYTHON_CMD" -m pip install -r "$REQUIREMENTS" -q
log_ok "Dependencies installed"

# ------------------------------------------
# 5. Verify EMQX connectivity
# ------------------------------------------
echo ""
log_info "Checking service connectivity..."

MQTT_HOST="${MQTT_BROKER_HOST:-localhost}"
MQTT_PORT="${MQTT_BROKER_PORT:-1883}"
EMQX_DASHBOARD_PORT=18083

check_port() {
    local host=$1 port=$2
    "$PYTHON_CMD" -c "
import socket, sys
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(3)
try:
    s.connect((sys.argv[1], int(sys.argv[2])))
    s.close()
    sys.exit(0)
except:
    sys.exit(1)
" "$host" "$port" 2>/dev/null || return 1
}

if check_port "$MQTT_HOST" "$MQTT_PORT" "EMQX MQTT"; then
    log_ok "EMQX MQTT broker reachable at $MQTT_HOST:$MQTT_PORT"
else
    log_warn "EMQX MQTT broker NOT reachable at $MQTT_HOST:$MQTT_PORT"
    log_warn "Start it with: docker compose -f docker-compose.dev.yml up emqx postgres-auth -d"
fi

if check_port "$MQTT_HOST" "$EMQX_DASHBOARD_PORT" "EMQX Dashboard"; then
    log_ok "EMQX Dashboard reachable at $MQTT_HOST:$EMQX_DASHBOARD_PORT"
else
    log_warn "EMQX Dashboard NOT reachable at $MQTT_HOST:$EMQX_DASHBOARD_PORT"
fi

# ------------------------------------------
# 6. Summary
# ------------------------------------------
echo ""
echo "============================================"
echo "  Setup Complete"
echo "============================================"
echo ""
echo "  Venv:    $VENV_DIR"
echo "  Python:  $($PYTHON_CMD --version)"
echo ""
echo "  Next steps:"
echo "    1. Activate venv:"
if [[ "$OS" == "windows" ]]; then
    echo "       source test/.venv/Scripts/activate"
else
    echo "       source test/.venv/bin/activate"
fi
echo "    2. Run tests:"
echo "       python test/test.py"
echo "    3. Run specific module:"
echo "       python test/test.py --module mqtt"
echo ""
