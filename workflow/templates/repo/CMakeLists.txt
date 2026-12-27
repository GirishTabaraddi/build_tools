cmake_minimum_required(VERSION 3.21)
project(@PROJECT_NAME@ LANGUAGES C CXX)

set(WS_WORKFLOW "${CMAKE_SOURCE_DIR}/build_tools/workflow/cmake/Workspace.cmake")
if(NOT EXISTS "${WS_WORKFLOW}")
    message(FATAL_ERROR "build_tools submodule is missing. Run: git submodule update --init build_tools")
endif()
include("${WS_WORKFLOW}")

# One executable per folder in the units directory (see ws.json).
ws_add_units()
