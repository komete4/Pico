@echo off
setlocal
title Pico Local
set "PICO_POWERSHELL=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
if exist "%SystemRoot%\Sysnative\WindowsPowerShell\v1.0\powershell.exe" set "PICO_POWERSHELL=%SystemRoot%\Sysnative\WindowsPowerShell\v1.0\powershell.exe"
"%PICO_POWERSHELL%" -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0runtime\Start-Pico.ps1" -Language es
set "PICO_EXIT=%ERRORLEVEL%"
if not "%PICO_EXIT%"=="0" pause
exit /b %PICO_EXIT%
