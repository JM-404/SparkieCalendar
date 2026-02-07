#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_BIN="${JM_AGENT_PYTHON:-$ROOT_DIR/.venv/bin/python3}"

if [ ! -x "$PYTHON_BIN" ]; then
  echo "[start] Python not found at $PYTHON_BIN"
  echo "[start] Set JM_AGENT_PYTHON or create venv at $ROOT_DIR/.venv"
  exit 1
fi

if [ ! -f "$ROOT_DIR/dashboard/package.json" ]; then
  echo "[start] UI not found at $ROOT_DIR/dashboard"
  exit 1
fi

if [ ! -d "$ROOT_DIR/dashboard/node_modules" ]; then
  echo "[start] Installing UI dependencies..."
  (cd "$ROOT_DIR/dashboard" && npm install)
fi

echo "[start] Starting Tauri dev (this will spawn FastAPI automatically)"
export JM_AGENT_PYTHON="$PYTHON_BIN"
export PYTHONPATH="$ROOT_DIR"

(cd "$ROOT_DIR/floating" && cargo tauri dev)
