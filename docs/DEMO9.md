# Krishi AI · Demo.9

**Private Android build 0.2.0+7, December 30, 2026.** Local crop damage
screening requires the farmer to confirm the crop. The [crop identification
experiment](CROP_ROUTING.md) failed independent validation. The app ships
only maize, rice, soybean and tea. The phone evidence in
[HARDWARE_VERIFICATION.md](HARDWARE_VERIFICATION.md) is for Demo.8.

## Install on the existing Galaxy A55 later

Keep the old primary application. The A55 used Field because the primary
signing certificate was different. Use the same Mac signing key and only
the Field APK for this update. First verify the archive. When authorized
for installation, connect one unlocked device and check the device list.

```bash
cd ~/KrishiAI
source mac_env.sh
.venv/bin/python delivery.py verify
adb devices
adb install --user 0 --no-incremental -r artifacts/release/KrishiAI-v0.2.0-demo.9/android/KrishiAI-Field.apk
adb shell am start -W -n in.krishi.krishi_ai.field/in.krishi.krishi_ai.MainActivity
```

Stop on any signing or downgrade error. Never uninstall, clear data or
force a downgrade. The original Demo.8 folder is preserved. An older
archive does not guarantee a data-preserving downgrade.

## Demonstrate without a server

1. Select a language. Use Create account and a unique name of 2–40
   characters with a password of 10–128 characters, or Continue as guest.
   Registration signs in locally. Keep the device locked when unattended.
   Sign out in Profile before handing over a shared phone.
2. Existing Demo.8 local records remain in **guest** history. This history
   is shared. In a member profile, choose the copy action and confirm it
   on the next screen to copy all shared guest records. The originals stay
   shared. Existing matching IDs are skipped. Member scans stay separate.
   Export only permitted reports. A shared or saved report leaves app storage.
3. From Home tap Camera or Gallery, then choose the crop. Alternatively
   choose a crop first. Check the preview, tap the crop to correct it, or
   use Camera or Gallery again. Use the credited sample gallery for a
   demonstration. Photograph one tea leaf against white paper. Show the
   margin. An insect need not appear.
4. Tap Analyse photo. Red indicates suspected damage. Green is the healthy
   label. Amber covers insufficient evidence and other conditions needing
   inspection. Open model details for the score. It does not measure severity.
   For rice, inspect nearby shoots and heads for similar symptoms. See
   [TNAU symptom and scouting guidance](https://www.agritech.tnau.ac.in/expert_system/paddy/cppests_SB.html).
   Check neighbouring plants and consult a local specialist. No pesticide
   product or dosage is recommended. A model result cannot verify a treatment.
5. Use My farm to search, filter, compare, save, share, or preview a PDF.
   The dashboard counts saved photographs, not distinct plants or measured
   progression. Flag for review stores a local mark. It does not retrain
   a model or contact an expert.
6. Tap the microphone, review the notice, then say a displayed option.
   Try “Hey Krishi, scan my crop” during listening. Stop cancels the turn.
   Recognition and narration require compatible device services and may
   involve network audio. Manual controls remain available.
7. Allow foreground GPS when requested, or switch off GPS in Profile and
   type a town. The first lookup match can be wrong. Check the place name.
   Weather and supplier searches send approximate coordinates to online
   services. Weather is cached in memory. Check the timestamp and stale
   warning. Try 5, 15 or 30 km. A map listing is not proof of licensing,
   relevance or stock. External Maps search may return broader results.
8. Registered members always use offline scans. Only a guest can explicitly
   select the private FastAPI server for Grad-CAM. Keep its shared history
   private. See [API.md](API.md). No local password or token goes to FastAPI.

## Accounts and privacy

Android SQLite schema v2 contains members and feedback. Version 1 gains
feedback through an additive migration. Handles are case-normalized.
Password verifiers use a random 32-byte salt and PBKDF2-HMAC-SHA256 with
600,000 iterations via the cryptography package, following the
[OWASP password storage reference](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html).
A fresh random session token goes in platform secure storage. SQLite keeps
only its SHA-256 digest. Sign-out revokes it. Preferences use owner-prefixed
keys. Photos and records are app-private files in an owner directory.
The guest directory is the legacy store. Android backup is disabled.

There is no cloud sync, account recovery or password reset. If a password
is lost, keep the installation and create another account. It will have
a separate history. Preserve reports before signing out. The login protects
ordinary UI access. The database and images do not have separate per-user
encryption. A debug build with trusted USB access is unsuitable for sensitive
deployment. No public server authentication was added.

## Measured scope

- Mac verification passed 36 Python tests, Flutter analysis and 35 regular
  Flutter tests. The 21 separately run live tests passed. The screenshot
  test is opt-in. SQLite tests used a real in-memory database. Secure
  storage, image picker, speech and Android channels were simulated in
  Flutter tests. The six locale tests used a compact screen and larger text.
- JVM parity passed 124 input tensors and 202 decisions. Both APKs passed
  native library, package, CRC, signature and eight asset checks. No Demo.9
  install, Android native replay or airplane-mode result is claimed.
- A Mac public-location check returned one Bengaluru geocoding match, seven
  forecast days and three raw Overpass candidates at 5 km. No shop was visited.
- The private screenshots folder contains 412 × 915 Flutter test renders,
  including the Demo.8 home rendered from 52bb93d. The tea preview uses a
  credited gallery image and the uncertainty screen uses a test response.
  These illustrate layouts only. Recreate current views from mobile with
  `flutter test --dart-define=SHOTS=true --update-goldens test/shots_test.dart`
  on the prepared Mac. The baseline stays separate.
- Existing independent limitations remain. Soybean missed all 22 external
  caterpillar cases. Tea abstained on all 81 natural-background examples.
  Green mirid injury may look similar. Do not infer a species or prescribe
  chemical treatment based on a photograph.
- Pending work includes real credential storage and upgrades on the A55,
  recognition in six languages, accessibility with TalkBack, fully disconnected
  use, independent photo-quality checks, reminders and trusted treatment
  references. No validated blur detector or automatic crop model is enabled.
