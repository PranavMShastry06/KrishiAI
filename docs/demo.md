# Local demo

From repository root in PowerShell with Python 3.11 and Flutter on PATH, activate the existing environment with .\.venv\Scripts\Activate.ps1. On a fresh install create it with python -m venv .venv and install requirements.txt with pip using the PyTorch CPU index for the +cpu packages.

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

Choose a language and crop, then a daylight photo. Camera or gallery selection sends the photo to the configured server immediately. Leave the default loopback address for USB. Verify the same ID in history and share the text report. Pending means stored only. Re-submit after deployment. Test permission denial, offline mode and speech with installed voices. Tap the microphone and say the displayed menu label. Touch remains available. Weather and shop lookup send approximate coordinates to external services on demand. [Open-Meteo](https://open-meteo.com/en/terms) is for non-commercial use here. [OpenStreetMap](https://www.openstreetmap.org/copyright) via Overpass returns possible agricultural suppliers. Stock and licences are unverified.

## Training

Follow review.md first. Use only authorized originals. Run each crop separately. First fit downloads ImageNet weights. For GPU use a compatible free runtime with matching torch and torchvision and set CUBLAS_WORKSPACE_CONFIG=:4096:8 before Python. Avoid local GPU assumptions.

```powershell
python -m ml.train rice
python -m ml.train rice --arch mobilenet_v3_small
python -m ml.train rice --test
python -m ml.train rice --arch mobilenet_v3_small --test
```

Compare validation macro F1 and inspect per-class recall and confusion matrices in artifacts/*.val.json. Choose architecture and a rejection threshold using validation only before running --test once. Scores are softmax outputs, not calibrated probabilities. Check errors on independently reviewed insect-absent images and local field controls. Reject deployment if the model relies on backgrounds or visible insects. Preserve held-out results in *.test.json and archive privately before retraining. For an approved checkpoint use torch.load with weights_only=True and map_location="cpu", add a numeric threshold key in (0,1], then torch.save to artifacts/<crop>.pt and restart FastAPI. Check /health loaded_crops. Grad-CAM indicates model focus and cannot quantify damage.
