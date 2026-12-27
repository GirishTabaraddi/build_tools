#!/usr/bin/env bash
# Downloads the official Linux Ninja release into build_tools/ninja-linux.
# Usage: ./install_ninja_linux.sh            (version: NINJA_VER=1.12.1 ./install_ninja_linux.sh)
# Maintainer script: only needed when you change the bundled Ninja, then commit the result.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

NINJA_VER="${NINJA_VER:-1.12.1}"
wget "https://github.com/ninja-build/ninja/releases/download/v${NINJA_VER}/ninja-linux.zip"

rm -rf ninja-linux
mkdir -p ninja-linux
unzip -q ninja-linux.zip -d ninja-linux
rm ninja-linux.zip
chmod +x ninja-linux/ninja

./ninja-linux/ninja --version
