@echo off
setlocal
title Preparar PHP para Pico
set "PICO_POWERSHELL=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
if exist "%SystemRoot%\Sysnative\WindowsPowerShell\v1.0\powershell.exe" set "PICO_POWERSHELL=%SystemRoot%\Sysnative\WindowsPowerShell\v1.0\powershell.exe"
"%PICO_POWERSHELL%" -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0runtime\Get-PHP.ps1" -Language es
set "PICO_EXIT=%ERRORLEVEL%"
pause
exit /b %PICO_EXIT%
