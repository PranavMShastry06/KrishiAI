# Krishi AI on Apple Silicon

[Demo.10 submission guide and current verification limits](FINAL_ACCEPTANCE.md). The final candidate requires crop confirmation. See [Demo.10 Galaxy A55 results](A55_DEMO10.md) for the tested Field build.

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

The primary private debug APK belongs in mobile/build/app/outputs/flutter-apk/.
Build checks enforce the tracked eight-file inventory before and after assembly.
### Verify preserved releases without using a phone

Run these read-only commands from the repository root.

```sh
.venv/bin/python -m ml.verify_migration --releases artifacts/release
.venv/bin/python -m ml.verify_migration --apk artifacts/release/CropSentry-v0.3.4-13/CropSentry-Field.apk
```

The first command checks discovered manifests in immediate release
subdirectories. It recognizes historical demo layouts and both Field
manifest names. It reports an error when there are no matching manifests.
Check the printed folder list against the intended inventory because a
folder with no manifest is outside the scan. Unlisted files are not
generally covered. The second command also compares the chosen APK's
model files with the current repository inventory. Neither check verifies
the signing identity. Keep trusted checksums and signing records separate.

### Deployment boundaries

Keep APKs local. Only use ./deploy_mac.sh in an authorized phone phase.
It delegates to delivery.py. In the checkout the configured target is
KrishiAI-v0.2.1-demo.10. The --field option selects that bundle's sibling
app. It does not select the latest CropSentry release. The two application
IDs maintain separate histories.

After a timeout, inspect the installed package version before any retry.
An activity start without a confirmed process is a launch problem. Preserve
the installation and its data. If optional USB forwarding fails, the app
can still run offline. Existing reverse mappings are left in place.

To create a new versioned package after review, run the HTTP replay,
python -m ml.render_docs and python -m ml.package_demo in the prepared
repository. Rendering requires Chrome and the locally cached Mermaid script.
Packaging refuses to replace a previous delivery. Verify with
python delivery.py verify. Use ./verify_mac.sh inside the private bundle
for manifest verification only. Building and testing require the repository. Never uninstall to bypass a signing mismatch.

For demo.9 keep the reviewed tea panel under artifacts/tea, gallery
under artifacts/demo7-samples and all four .pt files under artifacts.
Only a fresh tea audit needs python -m pip install pyarrow==27.0.0.
See [tea reproduction](TEA.md). Never overwrite the current checkpoints.

Demo.9 also requires the private gallery for screens. Run
`.venv/bin/python -m ml.brand_photos` from the checkout before Flutter
tests. The build script performs this automatically. Run the screenshot
command in [DEMO9.md](DEMO9.md) before a future packaging run. Preserve
the original before.png separately. Do not bundle arbitrary screen captures.
