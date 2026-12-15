@echo off
setlocal
cd /d "%~dp0" || exit /b 1
".venv\Scripts\python.exe" -u -m demo_launcher stop
if not errorlevel 1 exit /b 0
if not defined KRISHI_UNATTENDED pause
exit /b 1
