@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if exist ".venv\Scripts\python.exe" goto install
where py >nul 2>&1
if errorlevel 1 goto fallback
py -3.11 -m venv .venv || goto failed
goto install
:fallback
python -c "import sys;sys.exit(sys.version_info[:2] != (3,11))" || goto failed
python -m venv .venv || goto failed
:install
call ".venv\Scripts\activate.bat" || goto failed
".venv\Scripts\python.exe" -u -m demo_launcher setup || goto failed
echo Setup complete. Double-click start.bat to run Krishi AI.
if not defined KRISHI_UNATTENDED pause
exit /b 0
:failed
echo Setup failed. Check Python 3.11 x64, internet access and the error above.
if not defined KRISHI_UNATTENDED pause
exit /b 1
