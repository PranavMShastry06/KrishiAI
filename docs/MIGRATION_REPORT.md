# Windows to Apple Silicon recovery

December 29, 2026. Base main at ccbefeb, 110 reachable commits.
Origin is https://github.com/PranavMShastry06/KrishiAI.git.
The restore used the copied working tree. No retraining or device operations.

## Integrity

```bash
git fsck --full
git remote -v
git ls-remote origin main
git rev-list --count HEAD
git diff --ignore-cr-at-eol --exit-code
git config --local core.autocrlf input
find datasets -type f | wc -l
shasum -a 256 artifacts/*.pt
.venv/bin/python -m ml.verify_migration --apk artifacts/windows-migration/build/app/outputs/flutter-apk/app-debug.apk
```

Git reported only dangling objects. All 114 apparent edits were line endings.
All 5,463 dataset files were counted. SHA-256 matched all 531 entries across
the maize, rice and two soybean CSVs. Overlap is possible. No independent
checksum list covered the entire dataset.

| Checkpoint | SHA-256 | Corroboration |
|---|---|---|
| maize.pt | e2aa5a3696ed2082850222e8fcc9b45cf31dd384265ebc8e2832c5f71b0cd354 | Exact copy of pilot-704b02195ffc/efficientnet_b0.pt |
| rice.pt | ea44f1d909e2130d075e4f90c23ef758a8d7f48f587405753fa62be035e4aa39 | rice_mobile_test.json |
| soybean.pt | a46bb0e6e12ce82c2d56c363ac3f11f677654d813c47ebb1fc3d708fdab21c81 | soy_calibrated_test.json |

The three checkpoints live under artifacts/. The six original files under
artifacts/mobile matched docs/metrics/mobile-assets.json. The Android
runtime is artifacts/ort.aar. The unversioned and demo.3 manifests each
matched 85 files. The demo.4 bundle passed 91 entries and APK verification.
The README references demo.5 but that release folder was absent.
The Windows APK and generated directories were moved intact to ignored
artifacts/windows-migration. Its APK passed the embedded asset checks.
The original HTTP report was copied there before running new tests.

## Environment and checks

See [Mac setup](MAC_SETUP.md) for installation and test commands.
macOS 26.7.3 arm64, Homebrew 7.0.24, Git 2.54.0, Python 3.11.18,
PyTorch 2.15.0, torchvision 0.29.2, ONNX 1.24.0, ONNX Runtime 1.32.0.
The isolated environment passed pip check. MPS executed tensor arithmetic.
Model serving used CPU. Flutter 3.50.4, Dart 3.14.4, both VS Code
extensions 3.150.0, Android Studio 2026.2.3.7, JBR 25.0.4.1, Gradle 9.5.0,
command-line tools 24.0, API 36 revision 2, platform-tools 37.0.3,
build-tools 36.0.0 and NDK 28.2.13676358.

FastAPI health listed maize, rice and soybean. Wheat remained unavailable.
23 Python tests passed. PyTorch and ONNX agreed on all 117 decisions.
Java preprocessing matched 27 tensors. The HTTP run verified 35 maize,
31 rice and 33 soybean Grad-CAM images. The other 18 scans were uncertain.
Pillow flagged one oversized image during the soybean run. Limits stayed intact.
Flutter resolution and analysis passed. All 20 standard and 11 separate
live tests passed after scrolling to the Grad-CAM action in the localized test.

## Private Android build

Gradle also installed API 35 revision 2 and CMake 3.22.1. The following
commands passed. The build script checks archive integrity and embedded
hashes. The APK uses debug signing and remains local.

```bash
source ./mac_env.sh
(cd mobile/android && ./gradlew --version && ./gradlew help --console=plain)
./build_mac.sh
apk=mobile/build/app/outputs/flutter-apk/app-debug.apk
bt="$ANDROID_HOME/build-tools/36.0.0"
"$bt/apksigner" verify --verbose "$apk"
"$bt/aapt" dump badging "$apk" | head -3
shasum -a 256 "$apk"
```

in.krishi.krishi_ai 0.1.2+3, v2 signature verified, 299 MiB.
SHA-256 fa5c877c160b4fcf1f75adaab663544c2ecdff8d37b7ea3f67ea97cdd52df948.
Build warnings cover flutter_tts Kotlin plugin migration, legacy Android DSL,
Java 8 options and deprecated geolocator APIs. The JDK also warned about
native access in apksigner. Review these before upgrading the toolchain.

## Handoff

git push origin main returned HTTP 403 for bhargavaa2003. Obtain authorized
write access, then push the scoped local commits without rewriting history.
Next reconcile the absent demo.5 package with the verified debug APK and
review signing continuity before any future authorized device phase.
Physical acceptance and Windows execution were outside this Mac run.
