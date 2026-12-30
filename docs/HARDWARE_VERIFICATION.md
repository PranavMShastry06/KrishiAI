# Krishi AI Field on a Galaxy A55

[Demo.10 submission guide and current verification limits](FINAL_ACCEPTANCE.md). The final candidate requires crop confirmation. See [Demo.10 Galaxy A55 results](A55_DEMO10.md) for the tested Field build.

December 30, 2026 · Private Demo.8 · Android 17 (API 37) · SM-A556E ·
1080 × 2340 · 11,708,060 KiB reported RAM · en-IN · authorized USB.
One handset and a debug build. These are integration tests on existing data.
They establish neither field accuracy nor generalization to new farms.

## Installation and fix

The installed primary app, in.krishi.krishi_ai 0.1.0+1, used a different
signer. Its base APK had the same SHA-256 before and after installation
(b19adac388ad9bc5671c03685364a44665453fd325705419bcac18f38e0d72e4).
It was never replaced, uninstalled or cleared. Field has separate storage.

Demo.7 passed its 136-file manifest and signing checks. On that Field
build, choose Tea, select tea-tea_mosquito_bug-1.jpg and tap Analyse photo.
The result was “Model unavailable” twice. Replaying the picker file in the
installed engine traced ArithmeticException to FieldEngine.decode before
inference. BitmapFactory.Options.inSampleSize started at zero. Commit cd49049
sets it to one before calculating a power-of-two reduction. Models and
thresholds are unchanged. The same input completed after the update.

| Demo.8 debug package | Bytes | SHA-256 |
|---|---:|---|
| in.krishi.krishi_ai.field 0.1.5+6 | 183927455 | aca173bac233c9c8af748e7722a4d801ded0e72a4e007758a43f7913140a697a |
| in.krishi.krishi_ai 0.1.5+6 | 183927439 | ed1dc0866f0486a406f8a78426271e26ed7680e484cbb923c6968e4a0316a5c8 |

Both APKs passed v2 signing, CRC, ABI, package and eight asset hash checks.
Only Field was installed. Its on-device APK digest matched. English and local
mode persisted across the update. Cold Activity launch reported 3,252 ms
on the updated build. This excludes interaction and model loading.

## Native CPU replay

A temporary signed instrumentation used Field's installed classes, native
ONNX Runtime and private cache. The test redirected history to an empty
test directory. Each device input used the same file bytes as the desktop
ONNX reference. See qa/android/README.md in the source checkout. The
times include Android decoding, the quality gates, inference when eligible
and local saving. First is the first panel case for each crop. Later values
are medians of remaining panel cases, including abstentions.

| Crop | Panel | Completed | Correct | Damage hits | False alerts on controls | First ms | Later ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Maize | 40 | 35 | 35 | 14/14 | 0/26 | 383 | 50 |
| Rice | 34 | 31 | 31 | 13/14 | 0/20 | 153 | 29 |
| Soybean | 43 | 33 | 33 | 13/19 | 0/24 | 307 | 136.5 |
| Tea | 85 | 63 | 62 | 13/22 | 0/63 | 103 | 17 |
| Total | 202 | 162 | 161 | 53/69 | 0/133 | | |

All 202 decisions matched desktop, including 40 abstentions and one
incorrect accepted tea label. All 40 additional credited gallery cases
(39 files including a reused blank) also matched the desktop offline
reference. These overlap the panel. The largest observed absolute score
difference rounded to six decimals was 0.000004 where Android returned
a score. Maximum sampled process PSS after a scan was 187,237 KiB
(182.8 MiB), excluding Flutter UI and transient allocation peaks.

The app UID recorded zero received and zero transmitted bytes during this
loop. USB stayed attached. No reverse forwarding or backend was used for
local inference. Radios were left alone. An unplugged airplane-mode cold
start is still open. The replay rejected corrupt bytes without a record,
recovered on the next image and abstained on blank and dark inputs. A
3000 × 1000 EXIF orientation 6 test produced a 500 × 1500 stored photo.
Isolated history insert, list and deletion passed. The helper and test
cache were removed.

## Interactive checks

- Android Photo Picker, preview, Analyse and stored report passed. Observed
  model scores were maize chewing 90.94%, rice dead heart 99.00%, soybean
  chewing 80.54% and tea punctures 99.98%. These are individual outputs.
  A blank maize input abstained. The picker can change JPEG bytes.
- Samsung rear camera opened. A blank-scene capture returned an uncertain
  local report. Cancellation returned to Field. No live crop was assessed.
- Cold restart retained scans. Maize filtering and partial-ID search found
  the blank record. Cancelling deletion kept six records. Confirming that
  one deletion left the same five other IDs. Compare showed both tea dates.
- Tea PDF preview displayed the photograph, damage, possible cause, score,
  cautions and advice. Android Save wrote a 50,797-byte, one-page PDF to
  Downloads. Pulled and reopened on the Mac. Share opened the Android
  chooser and was cancelled. No recipient received a report.
- The installed renderer generated six additional four-page PDFs from
  localized strings with a photo. Android PdfRenderer reopened all 24
  pages. First-page excerpts showed readable distinct scripts. This is
  separate from exporting a real scan in each locale.
- Location denial showed a recoverable error. A one-time grant produced
  a GPS operation and current weather, seven forecast days and Open-Meteo
  attribution. The first 15 km supplier lookup showed unavailable. Google
  Maps search opened. Manual 12.971, 77.594 at 5 km returned four rows,
  map markers, OpenStreetMap attribution and a Maps handoff from a listing.
  A later 15 km lookup also populated. Network availability varies. Stock,
  licences, routing accuracy and physical shops were not investigated.
- Switched and saved English, Kannada, Hindi, Telugu, Tamil and Malayalam.
  Checked the screen labels against localized resources, scrolling for
  longer menus. Help narration triggered Google TTS audio playback events
  in all six. Playback logs cannot establish pronunciation or intelligibility.
- Dismissed the microphone explanation, exercised one-time access and Stop.
  A synthetic English “Open history” attempt ended with an unavailable
  message. The owner reported that speaking the command opened history.
  On inspection Home was visible. Treat voice recognition as partially
  verified. Recognition across accents and the other languages remains open.
- The app's dark theme and larger type changed the settings background,
  layout and stored preferences. Restored both to their original values.
  During an earlier tap sequence another app came to the foreground.
  Some taps may have landed outside Field. Remaining taps checked foreground
  focus. No external app change was verified.
- With explicit server mode and a temporary USB reverse, a credited tea
  image produced a completed puncture result, a visible Grad-CAM and one
  isolated server history entry. Removing the reverse caused a recoverable
  unavailable warning on history. Re-enabling local mode showed local
  records. The temporary FastAPI database and uploads were discarded.

## Reproduction and cleanup

Commands ran from the source checkout. Use the archived Demo.7 folder for
the historical verification. The current checkout now targets Demo.8.
Use the [field guide](offline.md) for the interactive sequence and signing
precautions. Never run an older APK over a newer installation.

```bash
source mac_env.sh
.venv/bin/python delivery.py verify
adb devices
adb shell pm path --user 0 in.krishi.krishi_ai
adb shell pm path --user 0 in.krishi.krishi_ai.field
# Historical first install only
adb install --user 0 -r artifacts/release/KrishiAI-v0.1.4-demo.7/android/KrishiAI-Field.apk
./build_mac.sh
"$ANDROID_HOME/build-tools/36.0.0/apksigner" verify --print-certs artifacts/field/KrishiAI-Field.apk
adb install --user 0 --no-incremental -r artifacts/field/KrishiAI-Field.apk
adb shell am start -W -n in.krishi.krishi_ai.field/in.krishi.krishi_ai.MainActivity
./verify_mac.sh
.venv/bin/python -m ml.flutter_check
.venv/bin/python -m qa.android.panel
# Run the signed helper as described in qa/android/README.md
.venv/bin/python -m qa.android.compare
```

The isolated server used ml.verify_api.instance() bound to loopback.
This run used `adb reverse --no-rebind tcp:8000 tcp:63258` for the
temporary port and `adb reverse --remove tcp:8000` afterward. For a repeat,
use the port emitted by the new instance. No reverse remained. The
stay-awake setting was temporarily changed from 0 to 2 and restored to
0. The 600000 ms timeout was unchanged. Removed only the five test media
entries after matching paths and SHA-256. Kept seven local scan records and
the exported tea PDF. Final state was English, light theme, standard text,
local mode and Home.

## Remaining acceptance work

Repeat on a disconnected handset, verify recognition and intelligibility
with speakers of each language, test TalkBack, maximum system font and
a smaller phone. Test distinct field photographs and difficult lighting
with consent. Keep existing independent failures visible. Soybean missed
22 of 22 independent caterpillar cases and tea abstained on 81 of 81
natural-background examples. Do not treat a model score as pest confirmation.
