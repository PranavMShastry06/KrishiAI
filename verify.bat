@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHON=.venv\Scripts\python.exe"
if not exist "%PYTHON%" set "PYTHON=python"
if exist "tests\test_routes.py" (
  "%PYTHON%" -m unittest discover -s tests || goto failed
  "%PYTHON%" -m ml.verify_pixels || goto failed
  "%PYTHON%" -c "from backend.app.services.registry import MODELS,load_models; load_models(); assert set(MODELS)=={'rice','maize','soybean','tea'}" || goto failed
)
"%PYTHON%" delivery.py verify || goto failed
if not defined KRISHI_UNATTENDED pause
exit /b 0
:failed
echo Check Python 3.11, the verified bundle and the error above.
if not defined KRISHI_UNATTENDED pause
exit /b 1
