# Local demo

From repository root in PowerShell with Python 3.11 and C:\src\flutter\flutter\bin on PATH, activate the existing environment with .\.venv\Scripts\Activate.ps1. On a fresh install create it with python -m venv .venv and install requirements.txt with pip using the PyTorch CPU index for the +cpu packages.

```powershell
python -m unittest discover -s tests
python -m ml.audit
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Keep the API private. It has shared unauthenticated history and stores photos on disk. Deleting a history record leaves its files. Use a trusted USB device with developer debugging approved. In another terminal from root run

```powershell
C:\Android\Sdk\platform-tools\adb.exe reverse tcp:8000 tcp:8000
cd mobile
flutter pub get
flutter gen-l10n
flutter analyze
flutter test
flutter build apk --debug
C:\Android\Sdk\platform-tools\adb.exe install -r build\app\outputs\flutter-apk\app-debug.apk
```

Choose a language and crop, then a daylight photo. Camera or gallery selection sends the photo to the configured server immediately. Leave the default loopback address for USB. Verify the same ID in history and share the text report. Tap Save and select Downloads. Reopen the UTF-8 text file. Check Grad-CAM on a completed scan and verify that wheat shows model unavailable. Test permission denial, offline mode and speech with installed voices. Tap the microphone and say the displayed menu label. Touch remains available. Weather and shop lookup send approximate coordinates to external services on demand. [Open-Meteo](https://open-meteo.com/en/terms) is for non-commercial use here. [OpenStreetMap](https://www.openstreetmap.org/copyright) via Overpass returns possible agricultural suppliers. Stock and licences are unverified.

## Reproduction and checks

Use the pinned pilots in [maize](maize.md), [rice](rice-progress.md) and [soybean](soy-progress.md). Each guide describes the prerequisites and checkpoint commands. Do not rerun training for an installed checkpoint. With the reviewed photos and weights present, run from the root in the activated environment.

```powershell
python -m ml.verify_api
python -m ml.flutter_check
C:\Android\Sdk\platform-tools\adb.exe devices -l
```

The Flutter test injects a real file instead of opening the Android picker. For physical testing enable developer options and USB debugging, connect a data cable and accept the computer fingerprint. Confirm the device status is device before running the reverse and install commands above. Repeat reverse after reconnecting. Keep the backend running. On the phone open http://127.0.0.1:8000/health in a browser first. Confirm loaded_crops before scanning. Check an offline scan with the cable disconnected, then reconnect and repeat the reverse command. Test a camera capture and gallery image, speech input and readout, location denied and allowed, weather, shop search and directions. Do not infer a licence from a map entry.
