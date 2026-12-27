@ECHO OFF
:: Usage:  build_tools\workflow\env.cmd
:: Optional: puts CMake, Ninja and MinGW from build_tools on PATH of the current window.
:: (ws.cmd does not need this.) No SETLOCAL on purpose: PATH must persist in the caller.
for %%I in ("%~dp0..") do set "WS_BT=%%~fI"
echo;%PATH%;| find /i ";%WS_BT%\CMake\bin;" >nul || set "PATH=%WS_BT%\CMake\bin;%WS_BT%\ninja-win;%WS_BT%\MinGW\bin;%PATH%"
where cmake
where g++
exit /b 0
