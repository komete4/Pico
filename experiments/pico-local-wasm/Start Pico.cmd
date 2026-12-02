@echo off
setlocal
title Pico Local WASM - internal prototype
set "NODE_OPTIONS="
set "NODE_PATH="
set "NODE_USE_ENV_PROXY=0"
"%~dp0runtime\node.exe" "%~dp0runtime\app\server.mjs" "%~dp0web" 8151 --open
set "PICO_EXIT=%ERRORLEVEL%"
if not "%PICO_EXIT%"=="0" pause
exit /b %PICO_EXIT%
