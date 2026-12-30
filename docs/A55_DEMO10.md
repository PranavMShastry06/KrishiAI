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
