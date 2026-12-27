#!/usr/bin/env bash
# Launcher for ws.py on Linux. Uses the Python from build_tools.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BT="$(cd "$HERE/.." && pwd)"
export WS_REPO_ROOT="${WS_REPO_ROOT:-$(cd "$BT/.." && pwd)}"

PY="$BT/Python312-linux/python/bin/python3.12"
if [ ! -x "$PY" ]; then
    if command -v python3 >/dev/null 2>&1; then
        echo "[WARN] $PY not found, using system python3" >&2
        PY="$(command -v python3)"
    else
        echo "[ERROR] No Python found. Run: git submodule update --init build_tools" >&2
        exit 1
    fi
fi

exec "$PY" "$HERE/ws.py" "$@"
