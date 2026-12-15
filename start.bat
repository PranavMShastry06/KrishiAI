@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not exist ".venv\Scripts\activate.bat" goto failed
call ".venv\Scripts\activate.bat" || goto failed
".venv\Scripts\python.exe" -u -m demo_launcher start
if not errorlevel 1 exit /b 0
:failed
echo Check the message above. Run setup.bat for missing packages.
if not defined KRISHI_UNATTENDED pause
exit /b 1
