@ECHO OFF
:: Launcher for ws.py on Windows. Uses the Python from build_tools.
setlocal EnableExtensions

set "HERE=%~dp0"
for %%I in ("%HERE%..") do set "BT=%%~fI"
if not defined WS_REPO_ROOT for %%I in ("%BT%\..") do set "WS_REPO_ROOT=%%~fI"

set "PY=%BT%\Python312\python.exe"
if not exist "%PY%" (
    echo [ERROR] %PY% not found. Run: git submodule update --init build_tools
    exit /b 1
)

"%PY%" "%HERE%ws.py" %*
exit /b %ERRORLEVEL%
