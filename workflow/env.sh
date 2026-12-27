#!/usr/bin/env bash
# Usage:  source build_tools/workflow/env.sh
# Optional: puts CMake and Ninja from build_tools on PATH of the current shell
# (ws.sh does not need this; it sets up its own environment).
# No 'set -e' here: this file is sourced into an interactive shell.
_here="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
_bt="$(cd "$_here/.." && pwd)"
for d in "$_bt/CMake-linux/bin" "$_bt/ninja-linux"; do
    case ":$PATH:" in *":$d:"*) ;; *) export PATH="$d:$PATH" ;; esac
done
echo "CMake : $(command -v cmake)"
echo "Ninja : $(command -v ninja)"
unset _here _bt
