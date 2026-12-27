@ECHO OFF
call "%~dp0build_tools\workflow\ws.cmd" %*
exit /b %ERRORLEVEL%
