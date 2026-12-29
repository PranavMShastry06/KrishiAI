@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHON=.venv\Scripts\python.exe"
if not exist "%PYTHON%" set "PYTHON=python"

set "ACTION=deploy"
if /I "%~1"=="--field" set "ACTION=deploy-field"
if not "%~1"=="" if /I not "%~1"=="--field" goto failed
"%PYTHON%" delivery.py %ACTION% || goto failed
if not defined KRISHI_UNATTENDED pause
exit /b 0
:failed
echo Check Python 3.11, the verified bundle and the error above.
if not defined KRISHI_UNATTENDED pause
exit /b 1
