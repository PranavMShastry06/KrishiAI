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
- faed41f saved-server and map fixes pushed. Android debug build completed with Flutter SDK C:\src\flutter\flutter\bin\flutter.bat. Local mobile/build/app/outputs/flutter-apk/app-debug.apk is 204798974 bytes, SHA256 64C374B53E4DD69EEFF8DB014E57B5A67651A2001EC4D622163174D12B71D82B. Verified ZIP CRC, three Flutter ABIs, report channel in kernel and DEX, and apksigner v2 using process-local JAVA_HOME set to C:\Program Files\Android\Android Studio\jbr because the shell default points to a missing JDK. flutter_tts Kotlin compatibility warning remains.
- Added Android UTF-8 report saving through the system document picker. python -m ml.flutter_check passed all six locales using a real held-out maize image, live FastAPI and a mocked document channel. Picker injection and a mocked channel do not verify Android hardware. ADB devices -l empty. Next connect an authorized phone, run the USB reverse/install steps in docs/demo.md and verify camera, file save/reopen, sharing, speech, GPS and external maps. For wheat obtain permitted cause-labelled originals with controls and capture groups. For tomato resolve conflicting labels and recover branch/session IDs before training.

## December 15 release verification
- Resumed 63ab0fa. All three CPU deployments present. No authorized ADB devices. Rechecked wheat catalog and damage segmentation research against docs/secondary.md and docs/wheat-review.md. No eligible new cause-labelled panel. No substitution.
- 11 backend tests passed in .venv including invalid input, inference failure cleanup, unsupported crop and SQLite reopen after server shutdown. Decode now runs off the event loop. Capture the ID before commit to avoid removing files after a successful commit. Open-Meteo returned three days. Overpass timed out. Next compare HTTP replay with pinned results and verify the rebuilt APK.
- b9cb24e backend reliability verified. Reused decoded RGB and pooled features for Grad-CAM. Removed unused OpenCV variants, external Grad-CAM, ttach, pandas and matplotlib pins after import review. Existing .venv retained. No clean installation performed. Real HTTP replay matched all prior counts across 117 images including 99 explanations. See docs/metrics/http.json. Timings under variable build load are descriptive only.
- 0766f7c pushed. Added localized invalid-upload feedback in six languages, operation labels, redirect refusal for scan uploads and error handling for speech and sharing. First live run exposed history inheriting a previous report scroll offset on Telugu maize and English soybean. Keyed lists by page and loading state. All 11 live cases passed after the fix.
- 3d7c1e0 verified with six locale navigation tests and five new failure tests. Simulated denied voice and location on 360x640, stalled loopback history and HTTP 503 passed. The separate 11 live cases used a temporary API, positive smoke fixtures for rice and soybean, maize in all six locales, unsupported wheat, blank and malformed files. Completed cases checked localized advice, mocked readout, save and share payloads, and reopened history by ID. Physical camera/gallery selection is injected. Next verify map and voice command handoff, analyze and check final APK.
- 0f5c2e2 mobile QA committed. Added three mocked platform tests. Final voice command opens crop selection. Test supplier coordinates route to Maps with a licence warning, and a simulated provider outage opens coordinate search. All three passed. Real shops, GPS, navigation, speech and file delivery require a device. flutter analyze --no-pub reported no issues. Next verify the final archive and persistent API startup.
- e011169 pushed. Private startup on 127.0.0.1:8000 verified /health and /models against local rice, maize and calibrated soybean fingerprints. Wheat unsupported. Existing database row count unchanged. Stopped verification server.
- Demo candidate v0.1.0-demo.1. Final debug APK mobile/build/app/outputs/flutter-apk/app-debug.apk, 204800803 bytes, SHA256 51FFF856D0931F810F1CC6327235B43674F0BCC36953D143703FACEE5045F55A. Combined PowerShell runner returned 1 despite Flutter reporting a successful build with the flutter_tts Kotlin migration warning. Independently verified fresh APK against Flutter SHA1 sidecar, apksigner v2, ZIP CRC and report channel. No weights or database packaged. Package in.krishi.krishi_ai 0.1.0+1, API 24 to target 36, ARM64, ARMv7 and x86_64. Internet, audio recording, coarse and fine location declared.
- ADB still empty. Next connect a trusted Android device and run the commands in docs/demo.md. Verify phone /health, camera and gallery, downloaded report, share, location and actual voices. Keep demo private. See docs/submission.md for evidence, limits and future scope.

## December 15 deployment
- Resumed e7b4150. Python 3.11.9 available as python, py unavailable. setup.bat used the existing .venv, all pinned versions matched and pip check passed. python -m ml.check_launcher verified occupied port protection, an unrelated listener surviving stop.bat, private /health with all three models, and acknowledged shutdown. ADB found no phone. Next verify the clean setup path, final branded APK and release.
- a33fc9b includes 13 offline slides and four Mermaid views. fa77359 selected two test photos per source folder by digest. No train or validation overlap by reviewed hashes. Of 26 gallery photos, 19 correctly accepted with readable overlays, seven uncertain, 7/8 damage alerts. Additional blank checks were uncertain on maize and unsupported on wheat. Preserve all outcomes under artifacts/demo-samples.
- f87701f Windows launchers committed. Reviewed Wheat Fungi Diseases and Wheat Coccinellid scope against the missing positive labels. Neither provides causal damage-only cases. Retained all four targets. All 11 Python regression tests passed. Flutter analysis clean.

## December 16 | Demo launcher
All 16 Python tests passed including launcher and Wi-Fi controls. ml.check_launcher confirmed occupied-port protection, healthy CPU loads for maize, rice and soybean, unavailable wheat and clean shutdown. ADB listed no device.

## December 16 | Wheat gate
Reviewed GranoScan and EasyAphid against the injury, rights and grouping requirements. Neither cleared the gate. The launcher check confirmed wheat unavailable. Preserved all four selectors.

## December 16 | Android branding
Renamed the unresolved launch_background to krishi_splash and linked the versioned themes. Flutter debug build succeeded despite a Kotlin daemon warning. Verified APK v2 signature, CRC, branded drawable and both launcher variants with Android SDK tools and ZIP inspection. API 24 through target 36, version 0.1.0+1. Rendering awaits hardware.

## December 16 | Flutter over laptop Wi-Fi address
All 11 live Flutter cases passed via 192.168.31.239 on an isolated port with actual CPU models. Six locales, rice and soybean positives, wheat unsupported, blank uncertain and invalid upload rejection. Host-only execution with injected picker. Restricted peer and spoofed forwarding tests passed. No external device connected.

## December 16 | Demo delivery
Flutter analysis clean and 14 additional widget tests passed. Open-Meteo returned three days and Overpass repeatedly returned 502. ADB still empty. Preflight verified 85 checksums, one APK, all sample hashes, four offline diagrams, replay counts, PDF and private weight fingerprints. Temporary packaged runtime loaded three local checkpoints, accepted a real maize sample and recovered its SQLite record across process restart. See verification.md for evidence, offline procedure and limits. Release under artifacts/release/KrishiAI. Tag v0.1.0-demo.2.

## December 26 | Recovery from 5b8f2c2
Saved AGENTS.md, docs/MASTER_PLAN.md and docs/EXECUTION_TRACKER.md. ADB lists one authorized device. Backend discovery ran 16 tests OK, repeat failed test_roundtrip during Flutter work. Retest isolated. See tracker for model metrics, blockers and next commands.

## December 26 | Presentation after 4064838
Added ER, use case and scan sequence views in docs/diagrams.md and a ten-minute walkthrough in docs/rehearsal.md. Checked seven Mermaid blocks and ten timed sections. Existing offline export still covers the original four diagrams. Next verify Android and CPU export per tracker.

## December 26 | fix: clean up managed photos after history deletion after 06e3f8c
Delete managed JPEG and overlay after committing scan deletion. Preserve shared and unrelated files. All 17 backend tests passed including HTTP retry. Next verify mobile services.

## December 26 | feat: export CPU ONNX classifiers and verify gallery parity after f629681
Ran .venv Python -m ml.export_mobile with onnx 1.24.0 and onnxruntime 1.32.0. Local artifacts/mobile graphs matched PyTorch class and both gates for 12 rice, 9 maize and 6 soybean gallery photos. Maximum absolute deviations 4.18e-7, 7.93e-6 and 3.88e-7 or less. Classifier only, no new accuracy claim. Next validate preprocessing, contrast rejection, memory and latency on Android before offline use.

## December 26 | feat: extend forecasts, retry shop lookup and filter scan history after 78caced
Six localized seven-day forecasts, 15 minute location cache, two Overpass attempts before Maps and local crop/date/ID history search. Analysis clean, 14 widgets passed, 3 services retested with host checks. Debug APK v2 verified, adb install -r successful, cold launch 3930 ms, dashboard controls seen. Later crop button unavailable for automation. Live providers and physical captures pending.

## December 26 | build: package verified Android demo 3 alongside stable demo after 48f08aa
Replayed 117 images via CPU API. 99 correct accepted, 18 uncertain, 99 overlays. Alert counts unchanged. Pillow warned about large source during resizing. Packaged artifacts/release/KrishiAI-v0.1.0-demo.3 and independently verified all 85 manifest hashes. Preserved demo.2. Next validate the unlocked phone workflow per tracker.

## Demo.4 recovery from 21d14e6
Identical attachment SHA256 4380EC7BFAA71D41ACB4F5BD3DD9470A8C046F9B850FFAC65CA97236E4B80DED. Confirmed three export pairs and user formatting diff. Updated AGENTS.md, MASTER_PLAN and EXECUTION_TRACKER. Next run Java pixel parity. Physical deployment deferred.

## December 26 | feat: match Pillow resizing and normalization on the JVM after ae66b7b
Java tensor matches on 27 of 27 decoded gallery images after matching Pillow 13 pass order. Blank rejected. Includes RGB conversion and scaling after decode only. Next compile native inference worker.

## December 26 | feat: verify private bundle and add future data-preserving deployment after ea0e110
Three isolated delivery tests passed using mocked subprocess calls only. No physical device operations. Scripts verify manifest and asset presence. Next inspect native build.

## December 26 | feat: quarantine conflicting and similar tomato images before grouping after 278a85b
Audited 9519 TLID files and kept all rows local and ineligible. Eight cross-label rows, 126 other duplicate rows and 4367 near candidates. BRACOL public files returned HTTP 403. No replacement or tuning. Next check Flutter tests and Gradle compilation.

## December 26 | feat: add local scan workflow, comparison, PDF actions and localized controls after 7f4c682
Flutter analysis clean. All 16 widget tests passed including six locales, channel-mocked offline preview, comparison and confirmed deletion, voice and map handoff. Added explicit server switch, GPS override, radii and cached distance ordering. Await native build and cold device checks deferred per latest instructions.

## December 26 | test: compare ONNX gates and class scores across 117 reviewed images after 8d1c655
CPU replay agreed with PyTorch on all 117 decisions. 99 accepted correct, 40/47 damage alerts, 0/70 false alerts. Soybean missed six chewing cases, four score rejections and two similarity rejections. Kept frozen calibration. Open-Meteo returned seven days and primary Overpass returned eight elements at the test coordinates. Next verify APK contents.

## December 26 | feat: run private ONNX graphs and generate local Android reports after 40781f0
Gradle compiled FieldEngine, MainActivity and ReportPdf after explicit PDF close fix. Updated Java source path and app 0.1.1+2. Verified Maven Central ORT 1.32.0 AAR digest against publisher, removed telemetry initializer. Next verify packaged contents and live server integration. Native execution awaits later phone phase.

## December 26 | docs: document offline and server modes with seven printable diagrams after 704cbc2
Rendered all seven Mermaid views and slide PDF using local headless Chrome. Android build completed with plugin warning. Live Flutter suite initially timed out during simultaneous build and passed 11 of 11 on a separate rerun. New hardware tests deferred. Next verify final widget suite and bundle.

## December 26 | test: verify seven-day cache and local PDF channel handoff after cfc3fb2
17 Flutter tests passed. Analysis clean. PDF fixture validates Dart transport only. Real Android font rendering remains pending. Next run python -m ml.package_demo and verify checksums.

## December 27 | build: verify private model assets and package Android demo 4 after 82dddd8
91 checksums verified twice and root verify.bat passed. APK v2 verified for three Android ABIs, target 36 and minimum 24. Next extend offline UI and repeat laptop verification.

## December 27 | fix: validate embedded graph and metadata hashes before device deployment after 1a9d0ad
Three delivery tests passed. Recomputed fixture manifest with altered model inventory fails verification. No device contacted. Next package demo.5 after build verification.

## December 27 | test: measure soybean sensitivity to light and orientation on validation data after 24b36a7
Ran all 14 verified validation images through the frozen ONNX model. Two decisions changed after brightening, no false alerts. No model change. Next verify the app bundle.

## December 27 | feat: add interactive service map, voice phrases and crop inspection guidance after c657857
All 20 widgets and Flutter analysis passed after scrolling the dashboard before service tests. Six language catalogs, original terrace header, local thumbnails, service bearings, weather symbols and localized voice aliases. Next verify native PDF preview.

## December 27 | fix: stop deployment on unauthorized devices and failed upgrades after 991fb26
Five delivery tests passed using mocked subprocesses. Checked missing tools, authorization handling and signing failure stop paths. No ADB access. Next check assembled private build.

## December 27 | test: ensure missing platform tools fail before any deployment command after d588924
Six deployment tests now passed. Added the missing executable scenario explicitly. Next verify full regression suite after packaging.

## December 29 | Mac recovery and portable launchers
Recovered ccbefeb with all 110 commits. Git fsck found only dangling objects.
114 line-ending deltas disappeared with repository-local core.autocrlf input.
All 531 CSV rows, six exports and 261 release manifest entries matched SHA-256.
Archived Windows generated files under ignored artifacts/windows-migration.
bash -n passed on all Mac scripts. Ten launcher and delivery unit tests passed.
The copied Windows APK passed archive and embedded asset verification.
No device operations. GitHub push dry run returned 403.

## December 29 | Native backend recovery
Python 3.11.18 arm64 passed pip check and the launcher's version checks.
MPS was built and available. A two-element tensor multiplied on MPS returned
[3, 3] on CPU. Production inference stayed on CPU. All 23 unit tests passed.
ml.check_launcher verified port conflict safety, health and clean shutdown.
ml.verify_migration matched 117 PyTorch and ONNX decisions and all bundles
under their respective manifest formats. ml.verify_pixels matched 27 tensors.
ml.verify_api completed 117 HTTP cases with 99 valid explanations and 18
uncertain results. Pillow warned about a 37,356,544-pixel image during the
soybean panel. The run passed without changing image safety limits.

## December 29 | Flutter restoration
Flutter 3.50.1 bundled Dart 3.14.0 and failed the app's ^3.14.3 constraint.
Advanced the SDK to 3.50.4 with Dart 3.14.4. Setup passed without lock changes.
The initial live Malayalam test looked for a lazily built row before scrolling.
Kept the assertion and scrolled to the visible Grad-CAM action. No app changes.
./verify_mac.sh passed with clean analysis, 23 Python and 20 Flutter tests.
All 11 separately enabled live cases passed with python -m ml.flutter_check.

## December 29 | Android debug assembly
Gradle 9.5.0 configured on JBR 25.0.4.1. ./build_mac.sh passed and verified
all six exports inside the private 0.1.2+3 APK. apksigner verified v2 and
aapt confirmed the package. See MIGRATION_REPORT.md for the digest and
toolchain warnings. GitHub rejected pushes with 403. No phone was accessed.

## December 30 | Recovery
GitHub now matches the Mac migration. Counted 5,463 dataset files. Ran
source mac_env.sh, .venv/bin/python -m ml.package_demo and .venv/bin/python
delivery.py verify against the pre-change build. Verified the reconstructed
demo.5 bundle including signature, archive and all six model assets.

## December 30 | Data and evidence
ml.panel_audit decoded 5,440 loose images, zero failures. No exact or close
pairs in the three deployed panels. ml.evidence replayed all 117 cases,
checked pinned metrics and generated docs/evaluation.html. No new source
passed training or external validation gates. No change to thresholds or weights.

## December 30 | Backend privacy and recovery
25 Python tests passed including SQLite reopen, managed overlay and failed
JPEG cleanup tests. ml.verify_api checked no-store headers on live history
and replayed 117 scans with 99 readable explanations. Large source image
warning reproduced before resizing. No change to response shapes.

## December 30 | Farmer interface and service recovery
Added localized photo guidance, microphone disclosure, crop cards, score
bar, persistent dark mode and accessible text size. Bounded stale weather
to the same location and day under two hours. Discard incomplete map
results. Flutter analysis passed, 24 standard tests and 11 live cases passed.
Physical speech and GPS remain deferred.

## December 30 | Native parity and private APKs
./build_mac.sh built and signature-checked two 0.1.3+4 universal debug APKs.
Both passed six asset hashes. Three ABIs remain. Compressed native libraries
reduced the primary APK to 178,188,045 bytes with install-time extraction.
ml.verify_pixels matched 27 tensors after removing a full-image transpose.
ml.verify_decisions replayed 117 ONNX results in the actual Java gate. Four
failed similarity and 14 failed score. Android history now isolates corrupt
records. demo.3 and .4 used another signer, so the Field variant has its own
ID and provider authorities. Both manifests checked with aapt. No phone use.

## December 30 | Delivery tooling
Both APKs passed validate_apk and all seven mocked delivery checks passed.
./verify_mac.sh passed 26 Python and 24 Flutter tests, clean analysis and
both Java parity checks. Live Open-Meteo and Overpass HTTP 200 at public
sample coordinates returned seven days and eight entries respectively.
No supplier approval inferred. Mac and Windows scripts select Field only
when requested. Package staging verifies the manifest before publication.

## December 30 | Academic handoff
Updated API, provider, architecture, Mac, Android, dataset, submission and
testing guides. Verified local Markdown links and 80 consecutive viva
answers. Six ARB catalogs have 76 populated keys each. ml.render_docs
produced seven SVG diagrams and 13 PDF pages with text verified via PDFKit.
Reviewed later physical acceptance steps. No device or emulator access.

## December 30 | Demo.6 packaged
The original single-space manifest passed delivery.py but macOS shasum
rejected its format. Preserved the first candidate under ignored artifacts,
changed the writer to two spaces and reran python -m ml.package_demo.
Only the manifest differed. python delivery.py verify, bundled ./verify_mac.sh
and shasum -a 256 -c SHA256SUMS.txt passed for all 104 entries.
Manifest SHA-256 45db769462aaf4d08cf58820b3bcdbb3723d810e3c33e7d9f8288f6f63c3121f.
No weights, datasets, credentials, APKs or release folders staged.

## December 30 | Tea data acquisition
Checked Git history and origin at 122 commits. Mendeley listings accessible
but file requests returned 403. Verified the three CC BY 4.0 source records
and corresponding AgML citations. Installed pyarrow 27.0.0 only in .venv.
Verified range responses for all mirrors and SHA-256 of the first A shard.
Private downloads use 16 MiB resumable parts. Run python -m ml.tea_fetch.

## December 30 | Tea inventory
Ran python -m ml.tea_audit A --pairs on three hash-verified shards.
All 5,278 decoded. One repeated pixel image and 2,642 perceptual candidate
pairs require quarantine. Flags are candidates, not confirmed identities.
python -m unittest discover -s tests -p test_tea.py passed 3 cases.
Use python -m ml.tea_audit ABC --pairs after the remaining downloads.

## December 30 | Tea development split
Reviewed A class examples and 803 shortlisted thumbnails. Locked 452
training and 128 validation images by EXIF date after visual exclusions.
Run python -m ml.tea_review. See docs/TEA.md for the pre-score protocol.

## December 30 | First tea models
Ran python -m ml.tea_train on MPS. Cached five training views per image
and one validation view. MobileNetV3 Small beat EfficientNet-B0 on April
macro F1 (0.899 vs 0.836), accepted damage (16 vs 12 of 30) and size
(6.22 vs 16.36 MB). Both had zero accepted control alerts on calibration
data. Select MobileNet for independent testing. No production changes.
Five test_tea.py checks passed with unittest.

## December 30 | Assam first external check
Checksum verified. All 80,329 images decoded. Healthy block short by
671 zoom views. Ran python -m ml.tea_audit AB --pairs and family checks.
Verified 9,000 offsets by matching two rotated images and the flipped view
to the upright one. Reviewed 120 thumbnails, retained 101. python -m
ml.tea_eval failed the zero-alert rule on blister blight (2 false alerts,
17/34 damage correct accepted, 53/62 correct accepted, raw F1 0.783).
Keep this failure. Do not retune on those families. Next add blister
controls and reserve fresh disjoint groups, leaving C untouched.

## December 30 | Mixed training and CPU validation
Ran python -m ml.tea_mixed and python -c 'from ml.tea_mixed import train; train()'.
Reviewed 318 upright B thumbnails. No paired flags within 859 selected
A+B images. Frozen split 603/171/85. Both models retrained from ImageNet.
Select MobileNet before opening the test. With paper check, CPU validation
accepted 24/40 damage vs 18/40, 104/108 correct accepted vs 74/76.
Zero accepted false alerts each. Separate external C assessment pending.

## December 30 | Tea grouped pass and API
python -m ml.tea_release --deploy rechecked the validation and grouped
gates before creating artifacts/tea.pt exclusively. Test 84/85 raw, 62/63
correct accepted, 13/22 damage correct accepted, no false alerts. Scoped
to a single tea leaf on light paper. python -m ml.verify_api served all
four models, checked legacy unsupported wheat, history and 162 Grad-CAM
overlays in 202 cases. Original three crops retained their prior counts.
Large soybean source warning during picker simulation. No phone checks.

## December 30 | Gallery and mobile graph
python -m ml.demo_samples --folder demo7-samples created 38 attributed
derivatives plus a blank control. The first tea ONNX gallery comparison
failed at 0.00001866 above 0.00001. Disabled folding and ORT optimization
for tea only. python -c 'from ml.export_mobile import export; export("tea")'
passed at 0.00000436 or less. python -m ml.offline_panel matched 202
decisions, including 85 tea cases. Original graphs unchanged.

## December 30 | Android preprocessing
Added the paper guard, tea runtime options, eight-file Gradle inventory
and legacy release support. python -m ml.verify_migration --assets,
python -m ml.verify_pixels and python -m ml.verify_decisions passed.
124 host RGB tensors and paper decisions matched, as did 202 host Java
confidence and similarity decisions. Android compilation pending.

## December 30 | Six-language tea capture and reports
Registered tea for chooser and localized voice commands. Added probable
cause, competing blight warning and plain paper instructions to shared
report, PDF and speech text. Preserved old wheat history labels. Ran
flutter pub get, flutter gen-l10n, flutter analyze (clean), flutter test
(24 passed at this stage) and python -m ml.flutter_check (16 passed,
including real tea and maize requests in all six languages).

## December 30 | Regression and assembly
Extended live tests with tea in every locale and parameterized the
offline channel test for rice and tea. flutter test --no-pub
test/offline_test.dart passed all three cases including comparison and
PDF text. ./build_mac.sh built and verified both 0.1.4+5 APKs. No
installation. Kotlin plugin migration and Java native-access warnings.

## December 30 | Independent field challenge
All ten source objects checked against mirror SHA-256. ABC exhaustive
audit found no identical pixels shared across sources. C decoded 2,500,
including 788 file repeats and two conflicting groups. Quarantined 1,428
rows. Of 120 shortlisted photos, 81 retained. Raw F1 0.853. Both
the deployed system and model-only gates accepted zero. Field use failed.
A separate 29-image green mirid challenge gave ten offline and nine HTTP
puncture suggestions. No claim of species specificity. Reproduce with
python -m ml.tea_inventory and docs/TEA.md commands. Validation suites
passed before updating the warning (33 Python, 25 widget, 16 live).

## December 30 | Clarify competing injuries
Named green mirid injury alongside blister blight in the API and all
six catalogs. Regenerated localizations. Rebuilt both APKs, then repeated
./verify_mac.sh and python -m ml.flutter_check. 33 Python, 25 Flutter and
16 live checks passed. No threshold or checkpoint changes.

## December 30 | Model record and charts
python -m ml.evidence reproduced the four panels and updated the
confusion matrices. Logged cohort selection, measured timings, rejection
rules, source attribution, raw errors and failed external checks in TEA.md.

## December 30 | Presentation and handoff
python -m ml.render_docs rendered seven SVG diagrams and a 13-page PDF.
Updated report, slides, 80-answer rehearsal, API reference, installation,
gallery, desktop setup and Windows registry assertion. Ran the Python
assertion on Mac. Windows execution is unverified.

## December 30 | Release safeguards
Compared all three original .pt SHA-256 values and the six original
mobile asset hashes to demo.6. All unchanged. The new tea .pt matches
its gated evidence. Pin all four checkpoint digests for assembly and
check gallery versions against the HTTP replay. python -m ml.check_launcher
verified four models, a port conflict, unrelated listener survival and
clean stop on Mac. Final API replay counts matched the pinned evidence.

## December 30 | Resume at 6803060
The four-crop APKs, ten tea objects, two training rounds and 202
regression cases were complete. Preflight assembled and verified a
temporary 131-entry package. No permanent demo.7 directory had been
created. Recovered the completed python -m ml.panel_audit report. Of
13,656 loose files all decoded, including 859 tea records with zero
flagged pairs inside the selected panel. This loose-file snapshot predates
the Brazilian challenge. No interrupted training or tea download to repeat.
Next qualify independent soybean evidence, then seal the private release.

## December 30 | Independent soybean protocol
Pinned CC BY 4.0 mirrors for the 6,410-file Brazilian collection and
one 196-image Indian shard (40 bacterial blight and 156 Septoria). Both
initial objects passed SHA-256. Reused tea range downloader with explicit
source and target free-space check. Seven tea tests passed. Both
Brazilian mirror names cite one study. Do not count the second mirror
as new evidence. See soy-progress.md for precommitted comparison rules.

## December 30 | Soybean frozen-encoder comparison
python -m ml.soy_candidate used eight views on MPS for 46 training photos
and CPU head fitting. Best validation epoch 13 of 19. Accepted 5/5 damage,
13/14 overall, all accepted correct. Ran python -c 'from ml.soy_candidate
import regression; regression()'. The fixed MH test improved from 13/19
to 16/19 damage accepted, but produced one false alert on a disease control.
Disqualified the candidate. Original weights remain deployed. Still measure
both on external data. Private best head and full checkpoint retained.

## December 30 | External soybean grouping
Downloaded all three pinned objects. Ran python -m ml.soy_groups. All
6,606 decoded. All 6,410 Brazil JPEG hashes matched the cached publisher
class index. Added a 196-image India subset. Found 70 byte repeats.
Screened connected components with eight central rotations against the
earlier MH panels. Reviewed 200 representatives and retained 65 cases
and four separate beetle challenges. Three synthetic checks passed.

## December 30 | Soybean independent failure
python -m ml.soy_challenge locked 22 caterpillar, 24 healthy and 19
disease controls plus 4 beetle differentials. Ran challenge() and
transport() from ml.soy_challenge. Baseline 0/22 and candidate 2/22 correct
accepted damage, with zero and one false alerts respectively. The baseline
accepted 10 cases, only two correct. On picker JPEGs, desktop ONNX agreed
with PyTorch on all 65, but only one of nine accepted labels was correct.
HTTP had one of eight correct. Preserve the baseline and disclose missed
injury in deployment guidance. No field-readiness claim.

## December 30 | Preserve soybean and warn about misses
Updated the existing capture and report text, PDF and speech output in
all six locales, and completed API recommendations. Rebuilt both private
APK variants with ./build_mac.sh. ./verify_mac.sh passed with 36 Python
tests, dependency resolution, clean analysis and 25 Flutter tests.
python -m ml.flutter_check passed 21 live cases with soybean, tea and
maize uploads in all six locales plus rice and failure checks. No
checkpoint or mobile graph was changed. Physical phone testing deferred.

## December 30 | Final evidence refresh
python -m ml.evidence compared the original 202 panel decisions and
rendered the independent tea and soybean results separately. Updated
the report, rehearsal questions, installation cautions, model study and
13-page slide deck. python -m ml.render_docs also rendered seven diagrams.
The experimental soybean head stays outside both APKs and the release.

## December 30 | Demo.7 private delivery
From d453d17 ran python -m ml.package_demo, python delivery.py verify,
bundled ./verify_mac.sh and shasum -a 256 -c SHA256SUMS.txt. Both v2
signatures and all 136 entries passed. Exact file inventory checked.
Manifest SHA-256 9fd13fbccc65b783207343723e58704997e38cb4cd4006de411bc6bec0247930.
A temporary copy of packaged Python modules loaded all four trusted
checkpoints from the checkout. One credited damage image per crop
produced a completed result and a Grad-CAM file. No raw weights bundled.
The final HTTP regression preserved 162 completions, 161 correct labels,
162 decodable overlays, 53/69 damage hits and zero pest alerts on 133
controls. Independent challenges are separate. Git fsck --full returned
success with dangling objects left intact. No phone or emulator, ₹0 spent.

## December 30 | Android decoder recovery
Verified Demo.7 with .venv/bin/python delivery.py verify and all 136 hashes.
Installed Field alongside the differently signed primary app using adb install
--user 0 -r. On a Galaxy A55 running Android 17, selecting the credited tea
photo twice produced "Model unavailable". A temporary test instrumentation
replayed the picker file and traced division by zero to FieldEngine.decode.
Initialize inSampleSize to 1 before downsampling. Ran ./build_mac.sh for
both variants, verified Field's signer and updated with adb install --user 0
--no-incremental -r artifacts/field/KrishiAI-Field.apk. Version 0.1.5+6
retained language and offline mode. The same native scan now completed
with punctures (score 0.999774). Gallery to saved report also succeeded.
No uninstall, model change or app data reset.

## December 30 | Connected regression on the installed Field build
Ran .venv/bin/python -m qa.android.panel and the signed test-only
instrumentation in qa/android/README.md against the installed Field engine.
Ran .venv/bin/python -m qa.android.compare. All 202 panel and 40 overlapping
gallery decisions matched the desktop ONNX reference. App UID traffic delta
was zero in both directions. Corrupt bytes, blank input, EXIF rotation with
downsampling, isolated history and deletion passed. Rendered and reopened
four pages in each of six scripts and inspected first-page samples.
./verify_mac.sh passed 36 backend and 25 regular Flutter tests with clean
analysis. Ran the 21 live cases separately via .venv/bin/python -m ml.flutter_check.
All passed. Kept inputs, device logs, PDF output and raw rows outside Git.

## December 30 | Private release target
Reserved KrishiAI-v0.1.5-demo.8 for the decoder fix. Updated delivery.py,
the packaging checks and quick start. Ran ml.package_demo.validate_apk
for the two rebuilt variants. Both passed v2 verification, package and
version checks, export hashes and native library inventory. Demo.7 remains
in its original folder. No model or dataset changes.

## December 30 | Physical evidence in demo materials
The deck conclusion still counted only the first three crops. Corrected
it to 53 of 69 accepted damage hits across four crops, matching the
on-device panel. Updated the viva distinctions between local and server
mode. Ran .venv/bin/python -m ml.render_docs with separate Demo.8 output
paths. The offline HTML contained seven diagrams. The exported deck had
13 PDF pages for 13 source sections. The credited gallery is unchanged.

## December 30 | Interactive acceptance and cleanup
Tested and documented Android gallery and camera, restart, search, filter,
comparison, isolated deletion, report preview, saving and cancelled sharing.
GPS denial and recovery, weather, supplier timeout, manual lookup and Maps
handoff exercised. Verified six locales and TTS playback events. Spoken
command evidence is partial. A temporary server returned one tea scan
and Grad-CAM. Removed forwarding, verified failure handling and restored
local mode. Restored stay-awake to 0 and removed only hash-matched test
gallery entries. See HARDWARE_VERIFICATION.md for commands and limits.

## December 30 | Demo.8 sealed
Ran .venv/bin/python -m ml.package_demo, .venv/bin/python delivery.py verify,
bundled ./verify_mac.sh and shasum -a 256 -c SHA256SUMS.txt. All 137
entries passed. Manifest SHA-256
1477bfd0eebef7856e29906b2f73630063c53e0d800982e98732402b89aa1b5e.
Packaged Field SHA-256 matches the installed 0.1.5+6 APK. No expenditure.

## Demo.9 | feat(ml): evaluate a quarantined crop router against external and tomato controls
Ran .venv/bin/python -m ml.crop_trial on MPS. 202/202 familiar, 49/150 external, 24/100 tomato rejections. Retain manual routing. Demo.8 verification passed 137 files.

## Demo.9 | feat(accounts): persist salted local verifiers and revocable sessions in SQLite
Resolved Flutter dependencies. flutter test test/accounts_test.dart passed with a real SQLite engine, wrong password rejection, schema upgrade and revocation.

## Demo.9 | feat(design): add Harvest themes, six-language labels and credited local photos
Verified four gallery hashes and CC BY credits. flutter gen-l10n and flutter analyze passed. Private photo copies remain ignored.

## Demo.9 | feat(auth): add local sign-in, separate scan stores and explicit guest import
Flutter analysis and 26 tests passed. Field compiled with per-member folders. Private accounts force local mode. Guest keeps Demo.8 scans. Disabled Android backup for the new account store. Phone checks declined.

## Demo.9 | feat(farm): add dashboard, crop cards, scan navigation and accessible decision cards
26 regular Flutter tests and 21 live Flutter cases passed. Rendered home, crop, camera and profile widget screenshots. Confidence is in details, not a severity bar.

## Demo.9 | feat(services): restrict input retailers and replace coordinate entry with place search
10 service, failure and category tests passed. Added GPS fallback via Open-Meteo town search, visible locality and cache time, radius controls and supplier retries. No live handset test.

## Demo.9 | fix(voice): prefer Indian locales and cancel stale recognition callbacks
13 speech, map, weather, permission and failure tests passed. Stop existing narration before speech input. Foreground UI shows partial speech and retry. Hardware voice quality remains unverified.

## Demo.9 | feat(capture): accept photos before manual confirmation and support profile nicknames
28 Flutter tests passed. Offline camera and gallery can now precede crop choice. The crop remains editable before analysis. No predictions from the rejected router.

## Demo.9 | test(accounts): exercise session restoration, guest switching and localized scan scope
All six localized phone layout tests passed at 360×740 with member-specific language and larger text. SQLite session restore, logout and guest switch passed with simulated secure storage and method channel.

## Demo.9 | test(ml): measure cross-source routing failures and replay the five-model chain
Collected 270 credited CC BY images with ml.crop_external. 21/94 correct species and 45/176 rejections. ml.crop_replay passed probability parity on 202 panel cases. The fifth graph remains quarantined.

## Demo.9 | test(ui): render private English screens and verify native-script language selectors
Opt-in golden rendering passed at 412×915. Inspected menu scripts, credited imagery and camera preview. Both 0.2.0+7 APKs built with all eight approved assets. Screens are Flutter fixtures, not handset captures.

## Demo.9 | docs(demo): publish account diagrams, crop rejection evidence and laptop acceptance
36 Python, 35 regular Flutter and 21 separately executed live cases passed. Static analysis clean. JVM checks matched 124 tensors and 202 decisions. Seven diagrams, ten species rows and 14 slide pages rendered. Physical acceptance remains deferred.

## Demo.9 | build(release): seal private Demo.9 with attributed preview screens and verified APKs
Ran ./build_mac.sh, .venv/bin/python -m ml.package_demo, .venv/bin/python delivery.py verify, bundled ./verify_mac.sh and shasum -a256 -c SHA256SUMS.txt. All 155 hashes passed. Both v2 signatures and all eight assets verified. Same signer as Demo.8. Manifest SHA-256 9343da68af1e5bc0738d17653de97ecfbba204d45c92a046199dc2d6d8e46869. Rechecked all 137 Demo.8 entries and git fsck --full. No extra expenditure.

## Demo.9 | fix(app): preserve language at sign-in and group optional scan details
Passed 21 live tests after introducing explicit Grad-CAM expansion. Added supplier refresh on populated lists and made session revocation independent of audio shutdown. Candidate 0.2.1+8.

## Demo.9 | feat(data): reserve licensed observer-disjoint species controls
Collected 143 distinct CC0 iNaturalist cases after screening. No shared observation, observer or SHA-256 with 270 earlier cases. Kept attribution, images and IDs private.

## Demo.9 | test(ml): compare calibrated crop heads and quantify border shortcuts
Ran ml.router_compare and evaluate_reserved on the M5. EfficientNet-B0 validation macro F1 .972, but 5/37 correct supported and 81/106 correct rejections on the reserved panel. No router deployment.

## Demo.9 | docs(submission): distinguish final laptop results from prior device acceptance
Ran ml.render_docs. Seven diagrams and 14 presentation pages. Candidate passed 36 Python, 35 regular Flutter and 21 live tests plus opt-in screenshots. No authorized device listed.

## Demo.9 | build(release): seal Demo.10 private packages and updated model evidence
Ran ml.package_demo, delivery.py verify, bundled verify_mac.sh and shasum -a256 -c SHA256SUMS.txt. All 158 entries passed. Manifest digest 1c3ec1bdde9238de0f3a380b9a121e16953f52f7334c1108869ca1ff7fa7b2b7. Device disconnected.

## Demo.10 | Physical upgrade and offline verification
Verified the signed Field update and eight guest IDs. Ran the connected
probe in airplane mode and qa.android.compare.summarize on the private
ten folder. All 242 decisions matched and 24 PDF pages reopened. Mac
regression passed. See A55_DEMO10.md for counts and timings.

## Demo.10 | Interactive acceptance
Tested local login, SQLite integrity and revocation, history isolation,
Gallery for all four crops, blank camera capture, PDF, GPS weather, nearby
shops, Maps handoff and six localized screens with speech playback. The
operator confirmed English history navigation. Passed the SHOTS test.
Signed out and restored phone settings. No critical bug reproduced.

## Demo.10 | Sealed private A55 submission
The original candidate remains intact. Added the updated device report and
six cropped captures to the private submission. Both APK checks, the bundled
verify_mac.sh and shasum -a 256 -c SHA256SUMS.txt passed for 165 entries.
Manifest SHA-256 3d85a94c720b72e5ecb056da1df0da5e170128acbf94006d56ea59f24777eaaf.
The archive passed unzip -tq and sidecar verification.
ZIP SHA-256 25f3bb749b2a2ce1fed71381b50a3cb1fc74b045a46296dcc9264ec86ec7d6c6.

## CropSentry | build(firebase): wire optional Android configuration and private profile rules
Installed FlutterFire dependencies and Firebase CLI 16.0.1 locally. flutter pub get and flutter analyze passed. Cloud service verification pending.

## CropSentry | feat(auth): isolate Firebase identities and limit profile migration fields
Ran flutter test including SQLite owner separation and the explicit five-field profile contract. All 37 standard tests passed. No scan payload is included.

## CropSentry | feat(auth): add cloud and local entry, recovery and opt-in profile copy
Android local build 0.3.0+9 passed APK asset and signer checks. In-place install retained 26 existing files. Verified login and logout on A55, saved three local screenshots. Entry validation and password masking test passed. Updated six language resources. SHOTS baselines refreshed locally and rerun successfully.

## CropSentry | fix(auth): distinguish recovery errors and cloud profile privacy notices
Ran flutter analyze, flutter test and the opt-in SHOTS test. All 38 standard Flutter tests plus the screenshot test passed. Both 0.3.0+9 packages passed the asset check. Field installed with the matching signer and restored the session.

## CropSentry | docs(auth): record Spark deployment and Galaxy A55 recovery checks
Deployed firestore.rules using Firebase CLI. Billing disabled and free tier confirmed. Verified real registration, password recovery, session persistence, migration, profile isolation and wrong-password rejection. Final A55 APK SHA-256 5e977c44ebcea29f829492c706779086b83bd5d1883db78424c87e14cc1acbc1. All 242 offline decisions matched. Verified seven release files and the screenshot ZIP. See FIREBASE.md.

## CropSentry | feat(android): rename app and exported reports to CropSentry
0.3.1+10 retained both app IDs and Firebase bindings. Both APKs show CropSentry and passed eight asset checks. Flutter analysis, 38 tests and refreshed SHOTS test passed. Matching signer update on A55 retained all 26 files. Installed hash matched and the device UI reported CropSentry.

## CropSentry | fix(api): report inference gates and class scores from the Grad-CAM forward pass
38 Python tests passed. Replayed the private JPEG through the server model and verified a similarity rejection without assigning a pest. Original confidence semantics retained.

## CropSentry | fix(android): preserve gate diagnostics and safely recheck legacy uncertain reports
Instrumented the Field build on a Galaxy A55 with 629 cases. Verified score sums, gate order, unchanged decisions and read-only recheck. All six PDF languages reopened. Passed 124 preprocessing and 202 Java decision comparisons.

## CropSentry | feat(mobile): explain uncertain scans and class scores in six languages
Flutter analysis, 44 regular tests and 21 live tests passed. Restored the tea backing guidance in PDF reports and checked the opt-in screenshot suite. Model details distinguishes rejected scores from diagnoses.

## CropSentry | fix(voice): refresh recognition callbacks and route commands across screens
Checked RECORD_AUDIO and recognition service declarations. Flutter analysis clean and 13 targeted tests passed. Awaiting USB for live voice.

## CropSentry | test(voice): exercise processing before final command and microphone denial
flutter test test/{field,services,failure}_test.dart passed 13 tests including the Crop Sentry wake phrase.

## CropSentry | test(voice): cover cancel and retry plus localized result and gallery phrases
Passed cancellation, retry and command normalization as part of 45 local Flutter tests.

## CropSentry | feat(results): present calibrated decisions, photo and localized voice actions in Field
Field 0.3.3+12 uses accepted scores only. Added Android handset mic mode and language-unavailable feedback. Verified 24 light and dark result layouts with real Android outputs, 45 local and 21 live tests. No changes to thresholds or training.

## CropSentry | test(results): check accepted confidence and suppress rejected percentages
flutter analyze clean. flutter test passed 45, with 22 opt-in skips. python -m ml.flutter_check passed all 21 including six languages and all crops.

## CropSentry | docs(verification): record field coverage, build checks and pending A55 acceptance
Recorded 629 Android decision comparisons on +11 and local +12 validation. APK checksum, previous signer and eight assets verified. No device listed for +12.

## CropSentry | feat(ipm): add six-language offline guidance and guarded Indian label references
flutter test test/treatment_test.dart passed six locale suites. Cross-checked PPQS label intervals, IPM sources and restriction lists. Require independent identification and local review. No maize or tea ingredient enabled.

## CropSentry | feat(field): share gated treatment guidance across scan cards, speech and PDFs
Field 0.3.4+13 passed analysis and all 21 live scenarios after tests distinguished repeated pest text and scrolled to longer translations. Signed in-place A55 installation preserved all 33 record hashes. Verified maize PDF preview, rice confirmation defaults and uncertainty suppression.

## CropSentry | test(field): verify treatment in offline PDF payloads, narration and history
52 Flutter passes, 21 live Flutter passes, 38 Python passes. No expert declarations made on hardware. Device display setting restored.

## CropSentry | docs(ipm): record source evidence, review limits and A55 verification
Published label provenance and renewal criteria. Private Field APK and treatment notes passed SHA-256 verification.

- check both review boundaries and retain IPM after expiry. Passed flutter test test/treatment_test.dart in mobile.

- reject malformed confidence even with both declarations. Passed flutter test test/treatment_test.dart in mobile.

- verify the complete crop, symptom and pest routing matrix. Passed flutter test test/treatment_test.dart in mobile.

- prevent saved report metadata from supplying expert attestations. Passed flutter test test/treatment_test.dart in mobile.

- require provenance and safety warnings in localized exports. Passed flutter test test/treatment_test.dart in mobile.

- check localized treatment and shop commands for voice collisions. Passed flutter test test/field_test.dart in mobile.

- keep shop access without treatment controls on uncertain scans. Passed flutter test test/offline_test.dart in mobile.

## CropSentry | docs(field): add a privacy-conscious three-report demonstration
Checked guide labels against the English catalog and verified local links. Flutter analysis clean and 57 local tests passed with 22 opt-in skips.

## CropSentry | docs(release): document private APK and model verification
Ran the README commands against Field 0.3.4+13. APK and treatment notes matched SHA-256 checksums and eight model assets verified.

- fix(weather): retain last valid observations on impossible sensor values. Flutter passed recovery services tests (00:01 +9).

- fix(weather): validate daily temperature ranges and rainfall before caching. Flutter passed recovery services tests (00:01 +10).

- fix(weather): prevent delayed responses displacing a newer farm forecast. Flutter passed recovery services tests (00:01 +11).

- fix(shops): skip malformed provider entries without discarding nearby suppliers. Flutter passed services supplier tests (00:00 +5).

- refactor(shops): share exact category filters between lookup and results. Flutter passed supplier services tests (00:01 +6).

- feat(a11y): name shop navigation and map reset in six languages. Flutter passed field offline tests (00:01 +8).

- fix(map): clear obsolete selection and zoom when results change. Flutter passed field tests (00:00 +5).

- fix(map): keep radius text readable on the light canvas in dark mode. Flutter passed field tests (00:00 +5).

- fix(profiles): validate incoming settings before touching device preferences. Flutter passed cloud session entry tests (00:02 +5).

- fix(migration): fail before uploading invalid local profile settings. Flutter passed cloud session entry tests (00:02 +6).

- fix(auth): bind profile writes to the active project and local owner. Flutter passed cloud session entry tests (00:02 +7).

- fix(auth): conceal a revealed password on loss of foreground focus. Flutter passed entry session tests (00:02 +2).

- fix(auth): mask credentials on submission including validation failures. Flutter passed entry session tests (00:02 +2).

- fix(auth): dismiss stale errors and reset notices when editing credentials. Flutter passed entry session tests (00:02 +2).

- feat(a11y): announce login validation and recovery feedback to screen readers. Flutter passed entry session tests (00:02 +2).

- fix(reports): omit missing legacy identifiers and dates from model details. Flutter passed diagnostics offline tests (00:01 +12).

- fix(diagnostics): suppress invalid score sets and stale rejected confidence. Flutter passed diagnostics offline tests (00:01 +13).

- fix(diagnostics): avoid rounding nonzero class probabilities to certainty. Flutter passed diagnostics offline tests (00:01 +14).

- feat(ipm): explain expired label reviews in cards, narration and PDFs. Flutter passed treatment offline tests (00:01 +15).

- refactor(ipm): bind the expert checkbox directly to the reviewed species. Flutter passed treatment offline tests (00:01 +15).

- fix(i18n): recover regional and invalid saved language preferences. Flutter passed flow entry tests (00:03 +9).

- refactor(i18n): route uploads by locale instead of menu position. Flutter passed flow tests (00:00 +9).

- fix(profiles): repair incomplete local settings from a validated server snapshot. Flutter passed cloud session tests (00:02 +7).

- fix(offline): keep legacy cloud profiles usable with optional defaults. Flutter passed cloud session tests (00:03 +7).

- fix(voice): bound stalled microphone setup and ignore late locale discovery. Flutter passed services failure tests (00:01 +10).

- fix(ipm): withhold guidance when stored model gates contradict acceptance. Flutter passed treatment offline tests (00:01 +16).

- feat(a11y): announce newly unlocked treatment guidance using the same text as exports. Flutter passed treatment offline tests (00:01 +16).

- fix(migration): check profile eligibility before ending a local session. Flutter passed cloud session entry tests (00:05 +9).

- fix(i18n): use consistent Unicode nickname limits before local and cloud saves. Flutter passed cloud entry tests (00:01 +9).

## CropSentry | docs(auth): explain profile recovery and local owner verification
Validated against profileFields, canRestoreProfile, requireCloudOwner and the passing isolated account tests. No live Firebase writes.

## CropSentry | docs(ipm): specify regression checks for archived scans and expired reviews
Verified treatment decisions with the passing six-language treatment suite using fixture dates only.

## CropSentry | docs(qa): record source regression results and device acceptance boundaries
Clean analysis, 76 Flutter passes, 21 live API passes and 38 Python passes. Preserved Field +13 APK checksum and eight verified assets.

- fix(uploads): reject animated inputs instead of silently choosing a frame. Passed unittest discovery for test_uploads.py.

- fix(uploads): distinguish storage failures from malformed image input. Passed unittest discovery for test_uploads.py.

- fix(privacy): create uploaded photos with owner-only POSIX permissions. Passed unittest discovery for test_uploads.py.

- test(uploads): verify orientation correction and metadata removal. Passed unittest discovery for test_uploads.py.

- test(uploads): preserve existing files on generated name collisions. Passed unittest discovery for test_uploads.py.

- fix(privacy): protect generated Grad-CAM overlays with private exclusive writes. Passed unittest discovery for test_*.py.

- fix(api): close uploaded streams on early form validation errors. Passed unittest discovery for test_uploads.py.

- fix(api): clean failed scan files even when database rollback raises. Passed unittest discovery for test_uploads.py.

- fix(history): prevent stale overlays from attaching to new records. Passed unittest discovery for test_uploads.py.

- fix(history): handle scan identifiers outside SQLite integer bounds. Passed unittest discovery for test_scan_history.py.

- fix(history): roll back failed deletions before touching scan files. Passed unittest discovery for test_scan_history.py.

- test(history): pin comparison order for simultaneous and imported scans. Passed unittest discovery for test_scan_history.py.

- fix(api): apply private cache headers to scan and history redirects. Passed unittest discovery for test_api_contract.py.

- refactor(api): derive language discovery from validated scan options. Passed unittest discovery for test_api_contract.py.

- fix(location): validate GPS and provider coordinates before use. Flutter passed services supplier tests (00:01 +8).

- fix(weather): refresh on explicit retry while preserving outage fallback. Flutter passed services recovery tests (00:01 +13).

## CropSentry | docs(api): explain private scan storage and recovery after failed saves
Ran the documented isolated suites. Nine upload, three history and two metadata tests passed.

## CropSentry | docs(qa): add weather refresh and location isolation acceptance checks
Verified the source with 78 local Flutter, 21 live and 52 Python passes. Existing Field release checksums and eight assets matched.

- feat(release): validate checksum syntax across Mac and Windows manifests. Passed unittest discovery for test_manifests.py.

- fix(release): reject duplicate and nonportable bundle paths. Passed unittest discovery for test_manifests.py.

- fix(release): require regular files without symlinked manifest components. Passed unittest discovery for test_manifests.py.

- refactor(migration): reuse verified manifest reader for legacy releases. Passed unittest discovery for test_manifests.py.

- feat(migration): include versioned CropSentry Field releases in checksum audits. Passed unittest discovery for test_manifests.py.

- fix(migration): recognize dual APK CropSentry releases with txt manifests. Passed unittest discovery for test_manifests.py.

- feat(cli): audit release directories without a training environment. Passed unittest discovery for test_manifests.py.

- fix(apk): reject missing or duplicate embedded model metadata. Passed unittest discovery for test_apk_inventory.py.

- fix(models): validate inventory checksums and reject shadowed JSON keys. Passed unittest discovery for test_apk_inventory.py.

- fix(privacy): block accidental packaging of training checkpoints. Passed unittest discovery for test_apk_inventory.py.

- fix(deploy): distinguish an install timeout from a confirmed failure. Passed unittest discovery for test_delivery.py.

- fix(deploy): refuse contradictory or incomplete installer output. Passed unittest discovery for test_delivery.py.

- fix(deploy): preserve existing USB port forwarding during optional setup. Passed unittest discovery for test_delivery.py.

- fix(deploy): require an explicit Android activity success line. Passed unittest discovery for test_delivery.py.

- fix(deploy): validate Android process evidence separately from installation. Passed unittest discovery for test_delivery.py.

- fix(registry): validate checkpoint structure before constructing the network. Passed unittest discovery for test_registry*.py.

- fix(registry): reject boolean and nonnumeric calibration gates. Passed unittest discovery for test_registry*.py.

- fix(registry): require reviewed crop-specific damage and pest mappings. Passed unittest discovery for test_registry*.py.

- fix(registry): validate cosine reference precision and unit length. Passed unittest discovery for test_registry*.py.

- fix(registry): prevent non-finite network state replacing a working crop. Passed unittest discovery for test_registry*.py.

- fix(registry): isolate availability label lists from live model metadata. Passed unittest discovery for test_registry*.py.

- fix(inference): stop invalid numeric outputs before scan persistence. Passed unittest discovery for test_rejections.py.

- feat(history): combine localized symptom, pest, crop and date search terms. Flutter passed history_search offline tests (00:01 +5).

- feat(history): announce empty search results in all six languages. Flutter passed history_search offline tests (00:01 +6).

- feat(history): reset the crop filter and search together without refetching. Flutter passed history_search offline tests (00:01 +6).

- feat(a11y): expose one precise confidence reading for the result ring. Flutter passed offline diagnostics tests (00:01 +14).

- feat(a11y): announce speech recognition state without reading partial transcripts. Flutter passed services failure tests (00:01 +10).

- feat(a11y): announce localized task progress instead of an ellipsis. Flutter passed services offline tests (00:01 +10).

## CropSentry | docs(mac): distinguish Field release audits from legacy deployment
Checked both read-only verification commands against preserved bundles and the Field +13 APK. Confirmed deployment target from deploy_mac.sh and delivery.py.

## CropSentry | docs(qa): record four-crop runtime agreement and acceptance checks
74 Python, 81 local Flutter and 21 live tests passed. All 202 desktop decisions agreed and 14 release manifests verified.
