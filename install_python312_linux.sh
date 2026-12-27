#!/usr/bin/env bash
# Downloads a relocatable Python 3.12 (python-build-standalone, via uv) into build_tools/Python312-linux/python.
# Usage: ./install_python312_linux.sh
# Maintainer script: only needed when you change the bundled Python, then commit the result.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

DEST="$PWD/Python312-linux"

# Use uv if it is installed, otherwise install it into a throw-away virtual environment.
if command -v uv >/dev/null 2>&1; then
    UV="$(command -v uv)"
else
    TMP_VENV="$(mktemp -d)"
    trap 'rm -rf "$TMP_VENV"' EXIT
    python3 -m venv "$TMP_VENV"
    "$TMP_VENV/bin/pip" install --quiet uv
    UV="$TMP_VENV/bin/uv"
fi

rm -rf "$DEST"
"$UV" python install 3.12 --install-dir "$DEST"

# Normalise the versioned folder name to "python" and drop uv's version alias symlink.
mv "$DEST"/cpython-3.12.*-linux-* "$DEST/python"
rm -f "$DEST"/cpython-3.12-linux-*

"$DEST/python/bin/python3.12" --version
