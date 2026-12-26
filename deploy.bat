@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHON=.venv\Scripts\python.exe"
if not exist "%PYTHON%" set "PYTHON=python"

"%PYTHON%" delivery.py deploy || goto failed
if not defined KRISHI_UNATTENDED pause
exit /b 0
:failed
echo Check Python 3.11, the verified bundle and the error above.
if not defined KRISHI_UNATTENDED pause
exit /b 1
