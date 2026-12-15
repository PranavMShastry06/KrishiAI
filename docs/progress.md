# December 14 audit and plan for December 17
- [x] Clean main at 60ed1a9. FastAPI stores validated uploads and SQLite history. Prediction pending, health hardcoded. CPU torch installed. Flutter available, adb absent from PATH.
- [ ] Audit and group reviewed originals. Four empty raw folders block real training.
- [ ] Train and independently evaluate two architectures, connect inference and explanations.
- [ ] Build localized Android capture, reports, speech and field tools.
- [ ] Verify APK on phone and rehearse demo.

## Implementation log
- f22fc1c planning and e1c78d9 audit pushed. Local audit returned zero images. Source triage in review.md remains provisional.
- 24e1e18 added model and inference paths. Three tests passed including both architecture shapes. Training rice exited with no approved originals. No field metrics or model files.
- Added isolated route coverage. Four tests passed in the full suite including pending uploads across four crops, history, deletion and invalid image handling. No phone listed by adb.
- Flutter 3.50.3 Android toolchain detected. Added six ARB locales, crop selection, upload, reports, voice and location tools. Replaced deprecated speech locale argument. flutter analyze --no-pub clean and flutter test --no-pub passed the English onboarding to rice capture flow. Hardware, live providers, translated copy and deployed explanations still need validation.
- Verified Mendeley maize archive. 1996 decodable images, 1933 unique and 28 additional similarity candidates. Pending provenance review. Initial APK attempt failed because sdkmanager split the NDK identifier. Direct installation started.
- Six locale navigation tests passed including all four crop labels. Static analysis clean. Android debug network policy limits unencrypted traffic to loopback for the USB demo.
- Five Python tests passed. The loopback HTTP test sent multipart images for all four crops, verified pending status and history, and rejected an unsupported crop.

## Android build verification
December 14. Direct Android CLI installation placed NDK 28.2.13676358 under the user profile. A directory junction connects that version to C:\Android\Sdk\ndk\28.2.13676358. Gradle installed platforms 35 and 36 and CMake 3.22.1. Debug build succeeded. flutter_tts warns about future Kotlin plugin compatibility.
- mobile/build/app/outputs/flutter-apk/app-debug.apk, 171014137 bytes, SHA256 5E1C4D1E6140203CFF4C4A9EF1AA9E2F0567F637C4B7CC261E7A2357B819A08E
- apksigner verified v2. ZIP CRC passed. Flutter kernel and arm64-v8a, armeabi-v7a and x86_64 libraries present. Package in.krishi.krishi_ai, minimum API 24, target 36.
- adb devices empty. No hardware test, live location or speech verification. No trained weights. Use docs/demo.md for the pending scan demo.

## December 15
- Resumed c296822. Manifest d6f1993 reproducibly screened 185 maize images. CC BY 4.0 attribution and limits in review.md and maize.md.
- Trained both frozen backbones on CPU. EfficientNet-B0 validation macro F1 0.9645 vs MobileNetV3 0.9312. Local artifacts/pilot-704b02195ffc contains resume files, features and best states. Selected model installed as artifacts/maize.pt. 40/40 screened test labels before abstention, 35/40 accepted, 14/14 damage cases without obvious insects. No field validation. Never retrain just to resume.
- Next run python -m ml.verify_api after integration, validate Flutter against it and verify APK. Physical phone not detected.
- Training and evaluation published at 439e075. First real scan exposed a Grad-CAM export HTTP 500. Detached heatmaps, added blank and feature-similarity rejection, and use unsupported for missing models. Replayed all 40 held-out photos through the actual FastAPI app with temporary SQLite, image storage and real JPEG processing. 35 correct accepted results including 14 chewing, 5 uncertain, 35 decodable explanations, median 176.08 ms HTTP on loopback. Other crops and blank input rejected. Five regression tests passed. Next verify the Flutter transport and translated reports.

- e900cce Flutter live test passed against isolated FastAPI with held-out image 433 supplied via injected picker. Six locale navigation tests and analyzer passed. New debug APK verified with apksigner v2, SHA256 AEF4471BEC1E0E52BB34FC76A75F5004AF6C7FF0943C131CC59352898C1D6C84. ADB empty. Next physical USB test when available.
- Additional four-class MobileNetV3 trained through epoch 8. Best epoch 2. Local checkpoints in artifacts/pilot-704b02195ffc/four. Reused test set 39/40 before rejection, damage-only 14/14. Details in docs/maize.md. Deployment remains EfficientNet. Next check rice and soybean originals and controls before adding crops.
- bbcdc36 four-class and damage-only evaluation pushed. Wheat rejected after CRC-checked host and symptom review. Soybean original catalog inventoried with 18 individually verified samples. See docs/secondary.md. Secondary work in progress, preserve .part downloads.
- Registry refresh loads and validates a single local crop before replacing its entry. GET /models exposes status and version per target. Seven Python tests passed, including independent refresh with the real maize checkpoint. Maize HTTP replay preserved 35 correct accepted scans, 5 uncertain and 35 heatmaps.
- 124d6f3 registry milestone. Flutter now distinguishes an unavailable crop model from an inconclusive image and localizes symptom groups across crops. flutter analyze clean. Six navigation tests and six live gallery-to-report tests passed through actual maize HTTP inference (python -m ml.flutter_check). Picker injection bypasses Android hardware. Next rebuild APK after completing model checks.
- 9340335 localized Flutter real tests published. Soybean MobileNet baseline complete, checkpoint artifacts/soybean-26b925dc766d. Held back because only two of six damage cases accepted. Next evaluate a separate candidate with fresh held-out photos and finish rice screening.

## December 15 recovery and HTTP verification
- Recovered 8916a3d with completed local checkpoints and no active trainer. Preserved maize 704b02195ffc and rice 9b2bb3273ed9. Fresh soybean bab3c4e accepted only 1/19 damage cases before calibration. Rice manifest 56a6f9c.
- Ran .venv\Scripts\python -m ml.verify_api against isolated SQLite and real JPEG uploads. Rice 31/34 completed correctly including 13/14 damage, maize 35/40 including 14/14 damage. Eight abstentions and 66 decodable Grad-CAMs. Wheat and soybean unavailable on this run. Metrics in docs/metrics/http.json.
- Keep wheat. Evaluate tomato separately per user. Next run localized export tests, backend suite and debug build. ADB has no device.
- Pushed fe9762c, 6269f63 and dd083c8. Rice verification checked 167 archive originals. Soybean eb38ffc51483 validation temperature 0.5 deployed locally with 33/43 correct accepted offline including 13/19 damage. This was a retrospective check. All nine backend tests passed. Open-Meteo returned three days, Overpass timed out. Six Flutter navigation tests passed.
- First soybean HTTP replay hit the 20 MP limit on a 6112-square original. Keep the server limit and reproduce the picker resize in the test harness. Next check all three pilots through HTTP, export tests and the APK. Architecture, training references and phone runbook updated.
- ffa3659 wheat evidence and separate tomato investigation, 8addd60 setup and architecture. Replayed all 117 test images with picker-like resizing of 47 originals. Pillow warned about the trusted hash-pinned 37 MP image before resizing. Server limits unchanged. Rice 31/34, maize 35/40, soybean 33/43 correct accepted, 18 abstentions, 99 decoded overlays, zero accepted false pest alerts. HTTP timings include laptop contention. No field inference claims.
- Flutter analyze clean. Live export assertion encountered nested scrollables in the test harness. Next rerun with the localized Save button directly targeted and verify Gradle output.
- 940bff3 three-crop replay and 6cfaffe separate tomato review. All 9,519 tomato images decoded but four cross-label pixel matches and missing capture groups block training. Wheat retained without weights.
- Added external Maps search when Overpass fails, directions and location-denial handling. Only a saved server can receive uploads. Flutter analysis clean, debug build passed. Hardware GPS and provider fallback still require a phone. Next verify localized report saving.
