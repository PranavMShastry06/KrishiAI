# Krishi AI on Apple Silicon

Run from the repository root. Keep the trusted local checkpoints, private
datasets, runtime AAR and verified mobile assets separate from Git.
Use Homebrew Python 3.11. The scripts install packages only in .venv.
Android Studio supplies the JDK and Flutter includes Dart.

```bash
brew install python@3.11
brew install --cask flutter android-studio android-commandlinetools
code --install-extension Dart-Code.flutter --install-extension Dart-Code.dart-code
source ./mac_env.sh
flutter --version
mkdir -p "$ANDROID_HOME/cmdline-tools"
if [ ! -e "$ANDROID_HOME/cmdline-tools/latest" ]; then
  ln -s "$(brew --prefix)/share/android-commandlinetools/cmdline-tools/latest" "$ANDROID_HOME/cmdline-tools/latest"
fi
sdkmanager --sdk_root="$ANDROID_HOME" "platform-tools" "build-tools;36.0.0" "platforms;android-36"
./setup_mac.sh
./verify_mac.sh
./build_mac.sh
```

Use Flutter 3.50.4 with Dart 3.14.4 or a compatible stable SDK.
If Homebrew provides 3.50.1, upgrade Flutter before setup. This migration
used the existing local SDK tag with a clean SDK checkout.

```bash
(cd /opt/homebrew/share/flutter && git merge --ff-only 3.50.4 && flutter --version)
```

Gradle installs NDK 28.2.13676358 on the first build. Allow time for the
download. No virtual device or iOS toolchain is needed.

Review the Android SDK licence prompt before accepting. Override JAVA_HOME
or ANDROID_HOME before sourcing mac_env.sh for a custom installation.
The Mac setup strips the Windows +cpu wheel suffix while retaining the
pinned base versions. MPS fallback applies to optional experiments.
The registry always loads on CPU.

## Local verification

```bash
source ./mac_env.sh
source .venv/bin/activate
python -m pip check
python -m unittest discover -s tests
python -m ml.check_launcher
python -m ml.verify_migration
python -m ml.verify_pixels
python -m ml.verify_api
(cd mobile && flutter pub get && flutter analyze && flutter test)
python -m ml.flutter_check
```

The launcher check needs port 8000 free. The HTTP panel writes
artifacts/http.json using a temporary database. Preserve an older report
before rerunning. For a persistent local API use ./start_mac.sh and run
./stop_mac.sh in another terminal. No Mac launcher probes the phone on start.

The private debug APK belongs in mobile/build/app/outputs/flutter-apk/.
Build checks enforce the tracked six-file inventory before and after assembly.
Keep all APKs local. Only use ./deploy_mac.sh during an explicitly authorized
phone phase. It requires the verified demo.5 release folder and installs
with data preservation. A standalone debug build cannot substitute for
that bundle. Never uninstall to bypass a signing mismatch.
