# Verification and release notes

[Demo.10 submission guide and current verification limits](FINAL_ACCEPTANCE.md). The final candidate requires crop confirmation. See [Demo.10 Galaxy A55 results](A55_DEMO10.md) for the tested Field build.

## December 30 | Demo.9 laptop verification

[Release evidence](DEMO9.md) and [routing experiment](CROP_ROUTING.md). The last device record remains Demo.8.

## December 30 | Demo.8 physical Android follow-up

Use [the hardware report](HARDWARE_VERIFICATION.md) for signing, the
Demo.7 decoder failure, updated APK hashes, Galaxy A55 measurements,
the 202-case offline panel and interactive checks. Both rebuilt APKs
passed asset and signature validation. Only Field was installed.
The Mac rerun passed 36 Python, 25 regular Flutter and 21 separate live
tests. Flutter analysis found no issues. Earlier entries below describe
their original verification dates and scope.

## December 30 | Demo.7 on Apple Silicon

Private Android 0.1.4+5, verified on the laptop. Both debug APKs passed
apksigner v2, archive CRC, four ONNX and four metadata SHA-256 checks,
ARM64, ARMv7 and x86_64 native runtime checks, package ID, launch
activity and requested permission checks. No installation or emulator.
The separate Field app accommodates signing conflicts.

| APK | Bytes | SHA-256 |
|---|---:|---|
| Primary | 183926367 | 65f6baeda36631805c5518f345f6246e1e2fb3419cc3c6e4d269b1e7147ab5d1 |
| Field | 183926379 | 955d35992d84f93a4a42edf552dbb4a79a102cffa303e3773913b04b1fecd364 |

| Executed | Outcome |
|---|---|
| ./verify_mac.sh | pip check clean. MPS available. Earlier bundles verified. 36 Python tests, clean Flutter analysis, 25 tests. 21 live tests run separately |
| python -m ml.check_launcher | Startup, four models, conflict handling and stop passed on Mac |
| python -m ml.verify_api | 202 real panel requests, 162 completed, 161 correct, 162 Grad-CAM images decoded, 40 uncertain. All original three aggregate outcomes retained |
| python -m ml.flutter_check | 21 passed, including maize, tea and soybean in six locales. Picker, voice and PDF delivery use mocks |
| python -m ml.verify_pixels | 124 exact host Java tensor and backing decisions, same decoded pixels |
| python -m ml.verify_decisions | 202 ORT decisions matched Java, 12 similarity and 28 score rejections |
| python -m ml.evidence | Four CPU panels matched stored decisions, maximum tea absolute error below 0.000005 |
| python -m ml.render_docs | Seven offline diagrams and 13 PDF pages |

The [tea study](TEA.md) records the failed first transfer, grouped test,
independent field failure and mirid challenge. See [confusion matrices](evaluation.html)
and [API counts](metrics/http.json). Earlier results below are historical.

Warnings included a large original image before HTTP simulation, the
flutter_tts Kotlin migration and JDK native access in signing tools.
Keep upload limits in force. Native Android execution, speech, PDF
rendering, performance, physical acceptance and native-speaker review
remain open. No production key was configured.

## December 30 | Demo.6 on Apple Silicon

Private Android 0.1.3+4. Both APKs passed v2 signature, ZIP integrity, six
model asset digests, native runtime libraries for ARM64, ARMv7 and x86_64
and manifest package, launch activity and permission checks. No Android
device or emulator ran either APK. The private bundle includes an independent
SHA256SUMS.txt inventory. There is no configured production signing identity.

| File | Bytes | SHA-256 |
|---|---:|---|
| KrishiAI-debug.apk | 178188045 | 93448acdd5bc725e09d9ea71514e87048b6f5b582f01da924585233afa8e01ad |
| KrishiAI-Field.apk | 178188057 | 6d88b4149e6e9ae790bd8b7c4320111f538e4934281689c8ca46f7ad130ae749 |

The Mac signer differs from the preserved demo.2 through demo.4 certificates.
Field uses a separate ID and distinct provider authorities. Follow
[the acceptance checklist](offline.md) before any handoff to a phone.
The build still warns about the flutter_tts Kotlin plugin migration.

| Executed check | Outcome |
|---|---|
| ./verify_mac.sh | Dependency check, CPU inference, 26 Python tests, clean Flutter analysis and 24 standard Flutter tests passed |
| python -m ml.flutter_check | All 11 live cases passed separately, using real loopback API and injected selections |
| python -m ml.verify_api | 117 cases, 99 correct completed decisions with overlays and 18 abstentions |
| python -m ml.verify_pixels | 27 exact normalized Java tensors for the same decoded RGB |
| python -m ml.verify_decisions | 117 matching Java gate decisions using desktop ONNX outputs |
| python -m ml.evidence | PyTorch and ONNX agreed for 117 decisions within the numerical comparison tolerance of 0.00002 for outputs |
| python -m ml.panel_audit | 5,440 images decoded. No close pairs within each selected panel |
| Live HTTP provider checks | Open-Meteo returned seven days and Overpass returned eight entries for 12.970, 77.590 within 15 km |
| Translation catalogs | Six matching sets of 76 populated keys. Native-speaker usability remains open |

The HTTP harness encountered a Pillow warning when reading a large source
before resizing. Application upload limits stayed in place. Provider tests
do not verify licence, stock or geographic accuracy. See the [charts](evaluation.html)
and [setup instructions](MAC_SETUP.md). Earlier results below are historical.

## December 26, v0.1.0-demo.4

This is a private debug build of Android 0.1.1+2. SHA-256 is 256285BC75C2293011F176815A227AAE98887B1AFAFC079E5F162C43B3AB2C80. Size is 314067317 bytes. It contains ONNX Runtime Android 1.32.0 for ARM64, ARMv7 and x86_64 plus three CPU graphs and crop metadata. Flutter warned about the flutter_tts Kotlin migration. No production signing key is configured.

The [field guide](offline.md) covers mode selection, reproduction and deferred phone checks. The [desktop CPU panel](metrics/offline-panel.json) records inference before server JPEG re-encoding. Predictions and both rejection decisions matched PyTorch on all 117 examples. The Java resizing and normalization harness matched 27 tensors using identical decoded pixels. No Android execution or physical PDF rendering is claimed.

The Python suite passed 20 cases, including three deployment tests using mocks. An Open-Meteo test at 12.970, 77.590 returned current temperature, humidity, precipitation, wind and seven forecast days. Primary Overpass returned eight entries for the 15 km query. A listing cannot verify inventory, assistance or licensing.

Remaining validation includes mobile memory and latency, camera decoding, PDF fonts, voice hardware, GPS, document delivery and cold restart. Other open work includes independent grouped data for a fourth crop and soybean, hands-free wake-word recognition and an embedded interactive map. This version uses external Maps.

## Historical checks for v0.1.0-demo.3

Debug APK SHA-256 B19ADAC388AD9BC5671C03685364A44665453FD325705419BCAC18F38E0D72E4, 204803041 bytes. Flutter SHA-1 matched and apksigner verified v2. Kotlin migration warning. No production signing configured. ADB installed with -r on one authorized phone and started MainActivity cold in 3930 ms. The dashboard exposed crop chooser, history, weather, shops, settings and help. Later the crop control was unavailable. Physical capture, permissions, speech, sharing and GPS await validation.

Analysis clean. Fourteen Flutter widget tests passed and three services tests passed again with host checks. Live supplier reliability remains unverified. Backend passed 17 tests including shared-file retention and HTTP persistence. One earlier HTTP test failed under load for an undetermined reason.

Desktop CPU ONNX agreed with PyTorch on class and both decision gates for 12 rice, 9 maize and 6 soybean gallery images. Maximum absolute output difference below 0.000008. Android execution and end-to-end offline scanning remain open.

## Historical checks for December 17

## Android demo build

Krishi AI 0.1.0+1, in.krishi.krishi_ai. The 204,801,077 byte debug APK passed apksigner v2 verification and archive CRC checks. SHA-256 is F46BA6BB4FBAE9BC3079C3762411B5D5A3F9017E225920AC4A780A0186006082. Minimum API 24, target 36. ARM64, ARMv7 and x86_64. Internet, microphone, coarse and fine location permissions plus the app-specific receiver permission are declared. Capture uses a system picker. The compiled resources contain krishi_splash, krishi_mark, API 24 launcher and API 26 adaptive icon. A Kotlin daemon warning did not prevent packaging. ADB detected no device. Visual rendering, installation and native permissions await a phone.

## Preserved evaluation

| Crop | Raw correct / incorrect | Accepted correct / incorrect | Deferred | Coverage | Correct alerts on damage only |
|---|---|---|---|---|---|
| Maize | 40 / 0 | 35 / 0 | 5 | 87.50% | 14/14 |
| Rice | 33 / 1 | 31 / 0 | 3 | 91.18% | 13/14 |
| Soybean | 41 / 2 | 33 / 0 | 10 | 76.74% | 13/19 |
| Total | 114 / 3 | 99 / 0 | 18 | 84.62% | 40/47 |

All three accepted subsets scored 100% on this small panel. All 99 accepted scans had decodable Grad-CAM overlays. These indicate influential regions and cannot prove causation. Seven damage images were deferred. No accepted false pest alerts among 70 controls. See metrics/http.json for the original and metrics/final-replay.json in the package for the same panel replayed. Count it once. Source and filename grouping cannot establish independent farms. Soybean calibration followed an earlier look at coverage and reused the test panel. Treat results as exploratory.

Maize chewing suggests fall armyworm. Rice dead heart or white head suggests stem borer. Soybean chewing suggests caterpillar or semilooper. Healthy and non-insect are controls. Other pest classes are unsupported. Wheat remains selectable with no eligible deployment or metrics. See wheat-review.md.

## Workflow

16 Python tests passed. The launcher exercised health, model loading, occupied port handling and shutdown. The live Flutter suite passed 11 cases over the laptop Wi-Fi address on the same machine with an isolated database. Maize ran in all six locales, with English checks for rice, soybean, wheat, blank and malformed images. Fixtures include selected positives. History retrieval used the API. Picker, speech output, saving and sharing used test doubles. No hardware audio, GPS, camera, file export or cross-device networking claims.

A direct Open-Meteo request returned three days. Overpass returned HTTP 502 repeatedly. If offline, use touch, USB and the supplied gallery. Skip live weather and shops. If the phone is absent, run start.bat on the prepared laptop, open http://127.0.0.1:8000/docs and try POST /scan/ with crop maize and samples/images/maize-fall_armyworm-1.jpg. Show GET /history/ and the matching ID. Use the presentation and recorded results if the backend is unavailable.

Flutter analysis found no issues. All 14 additional widget cases passed, including language selection, capture flow, denied permissions, timeout, 503, simulated voice input and Maps handoff during provider outage.

### Offline laptop command

The API explorer may need online assets. With start.bat running, use a second PowerShell window in the release folder for a live offline scan. This writes a real history entry.

    $result = curl.exe -sS -F "crop=maize" -F "image=@samples/images/maize-fall_armyworm-1.jpg" http://127.0.0.1:8000/scan/ | ConvertFrom-Json
    $result | Select-Object scan_id,status,damage_type,pest,confidence,recommendation
    Invoke-RestMethod "http://127.0.0.1:8000/history/$($result.scan_id)"



A temporary copy of the packaged backend with the three local weights loaded all three models, returned HTTP 200 and chewing on maize-fall_armyworm-1.jpg, then returned the saved maize record from SQLite after a fresh process restart. The distribution excludes the weights. Use the original laptop project for startup.
