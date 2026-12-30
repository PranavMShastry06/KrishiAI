# Galaxy A55 verification · Demo.10 Field

December 30, 2026 · Private Android debug build 0.2.1+8 · SM-A556E

## Upgrade

Verified all 158 original distribution entries with
`.venv/bin/python delivery.py verify`. Compared signing certificate SHA-256
with the installed 0.1.5+6 using `apksigner verify --print-certs`.
Used the [in-place installation command](FINAL_ACCEPTANCE.md). The installed
base APK matched the distribution SHA-256 after launch.

`5f00fa0115821c734ff866fde3c2950f5821289954e96bbca3765e46b24581cd`

All eight pre-upgrade guest record IDs remained. The companion APK was
verified on disk only. Never clear storage or uninstall to resolve a mismatch.

## Physical offline inference

Ran the [signed test probe](../qa/android/README.md) against the installed
Field engine with airplane mode enabled, Wi-Fi disabled and no reverse
tunnel. Android reported zero received and sent UID bytes across the cases.
Restored connectivity and removed the temporary probe and isolated cache.
The 202 evaluation photos and 40 demo samples had zero decision differences
from the saved references. Largest score difference rounded to six decimals
was 0.000004. This measures runtime agreement, not field accuracy.

| Crop | Panel | Completed | Correct damage / damage | First ms | Subsequent median ms | Extra samples |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Maize | 40 | 35 | 14/14 | 673 | 56 | 9 |
| Rice | 34 | 31 | 13/14 | 153 | 30 | 12 |
| Soybean | 43 | 33 | 13/19 | 320 | 140 | 6 |
| Tea | 85 | 63 | 13/22 | 101 | 18 | 13 |

Maximum sampled process PSS was 194125 KiB. Times include the probe's local
scan work. Abstentions count against damage recall. In particular, inspect
soybean directly and photograph tea against white paper. An insect is a
possible explanation only. Keep manual crop confirmation.

The probe exercised isolated history and reopened four rendered pages per
language with Android PdfRenderer (24 pages total).

## Laptop regression

Ran `./verify_mac.sh` then `.venv/bin/python -m ml.flutter_check`.
Dependency checks, 124 tensors, 202 Java decisions, 36 Python tests,
Flutter analysis, 35 standard Flutter tests and 21 live cases passed.

## Interactive checks

- An unknown login was rejected. Registered a synthetic local account.
  The new history was empty, and a force-stop and relaunch restored the
  member. SQLite integrity_check returned ok. The test row contained a salt,
  verifier and session. Guest scans were left separate.
- Checked the sign-in, home and profile layouts, dark theme and larger text.
  Changed and saved English, Kannada, Hindi, Tamil, Telugu and Malayalam.
  Confirmed localized voice, shops, weather, profile and help labels in each.
- Selected four credited photos through Android Photo Picker, reviewed crop
  and preview, and analysed each. Maize and soybean reported chewing, rice
  a withered central shoot and tea dark puncture marks. Each report showed
  local save confirmation. These are demonstration samples.
- Previewed the tea PDF, opened and cancelled the share chooser without
  sending, and saved a 50784-byte one-page PDF in Android Downloads.
- The opt-in layout test also passed with
  `cd mobile && flutter test --dart-define=SHOTS=true test/shots_test.dart`.
  Private screenshots under screenshots/A55 are physical captures cropped
  to exclude system bars. The member name is synthetic.
- Samsung Camera returned a blank-scene photo. Confirmed maize, previewed,
  analysed and received an uncertain result requesting a clearer photo.
- After logout the test session count dropped to zero. Password login
  restored one session and five test scans. Filtering by tea returned one
  report. Expanded Model details. Cancelled shared import before copying.
  Signed out again. All eight guest IDs still matched. The synthetic
  account and its five scans remain separate on the device.
- GPS returned current conditions and a seven-day forecast. A 15 km query
  showed four agricultural listings. Opened Area map and verified handoff
  to Google Maps. No stock, licensing, route or shop visit verified.
- The operator reported that “Open history” worked in English. The next
  automated inspection found Home. Android showed active Google speech
  playback for Help in all six languages. Hindi and English needed repeat
  observation. Pronunciation and other spoken languages remain ungraded.
- Restored automatic rotation, USB screen timeout behavior and connectivity.
  Removed the four temporary picker inputs after digest checks. The saved
  synthetic PDF remains in Downloads.

No critical failure reproduced. No rebuild or training was needed. This is
private demonstration evidence. It excludes full accessibility certification,
all-locale speech recognition, real-world crop validation, a completed guest
copy on this device and sending a report to a recipient.
