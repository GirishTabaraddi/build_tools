#!/usr/bin/env bash
# Short launcher: forwards to the shared workflow in the build_tools submodule.
exec "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/build_tools/workflow/ws.sh" "$@"
