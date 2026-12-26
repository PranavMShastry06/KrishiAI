# Local demo

For demo.4 start with the [offline guide](offline.md). Use verify.bat for laptop checks. Run deploy.bat only during authorized device acceptance. For a private build restore the six approved files listed in docs/metrics/mobile-assets.json under artifacts/mobile. Keep that folder free of unrelated data. Gradle uses ONNX Runtime Android 1.32.0 and the Android Studio JBR. A build without the assets cannot perform local classification.

## Optional backend and later USB instructions

Use PowerShell at the repository root. For a fresh Windows installation with Python 3.11, Android SDK and Flutter installed, create the environment once.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.15.0+cpu torchvision==0.29.2+cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

A fresh clone requires the crop-specific restoration and training steps below before inference. With local deployments already available, skip training. Use these commands to run the API.

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Keep the API private. It has shared unauthenticated history and stores photos on disk. Deleting a history record attempts to remove its unshared managed files. Use a trusted USB device with developer debugging approved. In another terminal from root run

```powershell
C:\Android\Sdk\platform-tools\adb.exe devices -l
C:\Android\Sdk\platform-tools\adb.exe reverse tcp:8000 tcp:8000
C:\Android\Sdk\platform-tools\adb.exe install -r mobile\build\app\outputs\flutter-apk\app-debug.apk
```

For a source rebuild, start at the repository root and repeat the install command from the mobile directory as shown below.

```powershell
$env:Path = "C:\src\flutter\flutter\bin;$env:Path"
Set-Location mobile
flutter pub get
flutter gen-l10n
flutter analyze
flutter test
flutter build apk --debug
C:\Android\Sdk\platform-tools\adb.exe install -r build\app\outputs\flutter-apk\app-debug.apk
```

Choose a language and crop, then a daylight photo. Camera or gallery selection sends the photo to the configured server immediately. Leave the default loopback address for USB. Verify the same ID in history and share the text report. Tap Save and select Downloads. Reopen the UTF-8 text file. Check Grad-CAM on a completed scan and verify that wheat shows model unavailable. Test permission denial, offline mode and speech with installed voices. Tap the microphone and say the displayed menu label. Touch remains available. Weather and shop lookup send approximate coordinates to external services on demand. [Open-Meteo](https://open-meteo.com/en/terms) is for non-commercial use here. [OpenStreetMap](https://www.openstreetmap.org/copyright) via Overpass returns possible agricultural suppliers. Stock and licences are unverified.

## One-click controls

Double-click start.bat in the prepared project directory. It checks pinned versions and local checkpoint files, reserves loopback port 8000 and queries /health after loading the CPU models. Check each crop line before scanning. The displayed LAN address is informational. Once exactly one authorized device is connected, the launcher attempts USB reverse forwarding without replacing a conflicting rule. The launcher leaves the ADB daemon and forwarding configuration alone on exit.

Use stop.bat from the same directory or press Ctrl+C in the launcher. The stop request identifies a single launcher session in ignored artifacts. It cannot stop a separately started Uvicorn process. An occupied port is left untouched. After an abrupt console close, a new start on a free port replaces stale launcher state. For a lifecycle test on a free port, run `.\.venv\Scripts\python.exe -m ml.check_launcher`.

For a new Windows PC, install Python 3.11 x64 and Android SDK Platform-Tools. Run setup.bat, then restore trusted local artifacts/maize.pt, artifacts/rice.pt and artifacts/soybean.pt before start.bat. The setup script also works when only python is on PATH. The full project can rebuild weights following the training references below. The runtime-only submission has no training data, weights or training scripts.

## Reproduction and checks

Use the pinned pilots in [maize](maize.md), [rice](rice-progress.md) and [soybean](soy-progress.md). Each guide describes the prerequisites and checkpoint commands. Do not rerun training for an installed checkpoint. With the reviewed photos and weights present, run from the root in the activated environment.

```powershell
$env:Path = "C:\src\flutter\flutter\bin;$env:Path"
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests
python -m ml.verify_api
python -m ml.flutter_check
C:\Android\Sdk\platform-tools\adb.exe devices -l
```

The Flutter test injects a real file instead of opening the Android picker. For physical testing enable developer options and USB debugging, connect a data cable and accept the computer fingerprint. Confirm the device status is device before running the reverse and install commands above. Repeat reverse after reconnecting. Keep the backend running. On the phone open http://127.0.0.1:8000/health in a browser first. Confirm loaded_crops before scanning. Check an offline scan with the cable disconnected, then reconnect and repeat the reverse command. Test a camera capture and gallery image, speech input and readout, location denied and allowed, weather, shop search and directions. Do not infer a licence from a map entry.

## Optional trusted Wi-Fi demonstration

Prefer USB. Only if the laptop still has 192.168.31.239 and the phone is on the same private Wi-Fi, stop the regular launcher and run the following from the original project. Replace PHONE_IPV4 with the phone's 192.168.31.x address from Wi-Fi settings.

    .\.venv\Scripts\python.exe -m demo_wifi PHONE_IPV4

Check http://192.168.31.239:8000/health in the phone browser and enter http://192.168.31.239:8000 in the app. If blocked, return to USB. Do not disable the firewall. The server permits the laptop and that phone IP only. Traffic is unencrypted and history is shared. Use only public samples. Stop with Ctrl+C and restore http://127.0.0.1:8000. The regular launcher remains loopback only.
