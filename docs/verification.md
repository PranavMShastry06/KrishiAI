# Verification and release notes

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
