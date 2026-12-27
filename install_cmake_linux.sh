#!/usr/bin/env bash
# Downloads the official Linux CMake release into build_tools/CMake-linux.
# Usage: ./install_cmake_linux.sh            (version: CMAKE_VER=4.5.0 ./install_cmake_linux.sh)
# Maintainer script: only needed when you change the bundled CMake, then commit the result.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

CMAKE_VER="${CMAKE_VER:-4.5.0}"
[ "$(uname -m)" = "x86_64" ] || { echo "[ERROR] x86_64 only (this machine: $(uname -m))" >&2; exit 1; }

ARCHIVE="cmake-${CMAKE_VER}-linux-x86_64.tar.gz"
wget "https://github.com/Kitware/CMake/releases/download/v${CMAKE_VER}/${ARCHIVE}"

rm -rf CMake-linux
mkdir -p CMake-linux
tar -xzf "$ARCHIVE" -C CMake-linux --strip-components=1
rm "$ARCHIVE"

./CMake-linux/bin/cmake --version
