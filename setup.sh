#!/usr/bin/env sh
set -eu

PROJECT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$PROJECT_DIR"

PYTHON_BIN=${PYTHON_BIN:-python3}
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
    echo "Python 3.11 or newer is required. Set PYTHON_BIN to its executable." >&2
    exit 1
fi

"$PYTHON_BIN" -c 'import sys; raise SystemExit("Python 3.11 or newer is required" if sys.version_info < (3, 11) else 0)'

if [ ! -x .venv/bin/python ]; then
    "$PYTHON_BIN" -m venv .venv
fi

.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install --editable .
if [ -f my-hermes-agent/requirements.txt ]; then
    .venv/bin/python -m pip install -r my-hermes-agent/requirements.txt
fi

if [ ! -f .env ]; then
    cat > .env <<'EOF'
# Required: an OpenAI-compatible API key.
ODEUIUS_API_KEY=
ODEUIUS_MODEL=gpt-4o-mini
# ODEUIUS_BASE_URL=https://api.openai.com/v1
EOF
    echo "Created .env. Add your API key before starting the agent."
fi

echo "Setup complete. Run: .venv/bin/python run_agent.py"
