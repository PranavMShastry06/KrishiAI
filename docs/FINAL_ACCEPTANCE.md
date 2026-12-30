# Private submission · Demo.10 · Android 0.2.1+8

Use artifacts/release/KrishiAI-v0.2.1-demo.10-submission for the final
report and screenshots. The original candidate below contains the same APK.
Preserve Demo.8 and Demo.9. This revision retains the [Demo.9 account
and scan workflow](DEMO9.md). Use the installation command below for the
new version. No fifth graph is present.

## Installation on the A55 after authorization

```bash
cd ~/KrishiAI
source mac_env.sh
.venv/bin/python delivery.py verify
adb devices
adb install --user 0 --no-incremental -r artifacts/release/KrishiAI-v0.2.1-demo.10/android/KrishiAI-Field.apk
adb shell am start -W -n in.krishi.krishi_ai.field/in.krishi.krishi_ai.MainActivity
```

Proceed only with one authorized A55 and a matching Field signer. Stop
on a signing conflict. Never clear or uninstall either application.

## Two-minute demonstration

1. Choose language and guest mode. Confirm On this phone. Use a credited
   sample from the private gallery. Tap Gallery, select the photo, confirm
   its crop and analyse. For tea, use a single leaf on white paper.
2. Show inspection advice and open Model details. The score does not
   measure damage. Grad-CAM appears inside details only for completed
   guest server scans. Use the optional private API only with consent.
3. Open My farm, search or compare, then preview a PDF. Cancel sharing.
   Show the blank sample and the request for a clearer photo.
4. Explain the decision to keep crop confirmation. EfficientNet recognized
   only 5 of 37 new supported observations. The damage panel still has
   53 correct alerts out of 69 damage photographs. These answer different
   questions. Neither estimates real farm yield or field accuracy.

## Verification boundary

The Mac passed 36 Python tests, static analysis, 35 regular Flutter tests,
21 live API cases and the opt-in screenshot test. Android Java preprocessing
matched 124 tensors and 202 decisions. SQLite migration, revocation, local
session restoration and guest switching used real in-memory SQLite with
simulated platform services. The latest change preserves a returning
member's stored language unless explicitly changed. The shop refresh
action also works on populated results. Public endpoint probes returned
one town match, seven forecast days and three raw shop candidates.
No business licence or stock was checked.

The [A55 report](A55_DEMO10.md) covers the signed Field update, account
checks, offline panel and interactive workflow. The companion APK has
no Demo.10 hardware result. No new field validation for soybean or tea.
Soybean missed 22/22 external caterpillar cases and tea deferred 81/81
natural-background cases. Keep the warnings.

See screenshots/A55 in the private submission for hardware captures.
The other layout examples include a simulated uncertain fixture.
See [CROP_ROUTING.md](CROP_ROUTING.md) for the model investigation.
