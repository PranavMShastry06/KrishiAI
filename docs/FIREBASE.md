# CropSentry · Cloud accounts · Android 0.3.0+9

The current Field build is a private Android debug APK. The Demo.10
submission remains a separate, preserved local-account release.

## Use the app

- Select **Cloud** to register with an email address and a new password
  of 10–128 characters. Enter an email and tap **Forgot password?** to
  request recovery. Sign out from Profile on a shared device.
- Use **This phone** with the original name and password for local history.
  Local passwords cannot be recovered by email. **Continue as guest**
  opens shared device history.
- To migrate, sign in locally, save the preferred profile, then choose
  **Profile → Copy profile to a new cloud account**. This signs out locally
  and opens a dedicated registration form. Review the notice and use a new
  password. Only completing registration copies the saved settings. Choose
  Sign in instead to cancel. An existing cloud identity is never merged.
- Cloud accounts use Firebase Authentication. Profile → Save writes only
  nickname, language, dark theme, text size and shop radius to Firestore.
  Sign out and sign back in to pull changes saved on another device.
  A restored session uses the cached device profile for offline startup.
  Concurrent saves replace the five settings as a group.
- Local accounts and guest history remain on the device. Cloud users have
  separate device histories. To see pre-migration scans use **This phone**.
  Scan photos, GPS, server addresses, reports, tokens and passwords are
  excluded from profile sync. The separate guest server mode continues to
  upload selected photos to the configured API for server inference.

## Rebuild on the prepared Mac

The dedicated project is `cropsentry-vtu-f36e8e7`. Billing is disabled.
The default Firestore database is Standard, free tier, asia-south1 (Mumbai).
Email/password authentication is enabled. Stay on Spark. No Analytics,
Functions or Storage integration is required.

Android's Google Services plugin reads the ignored file
`mobile/android/app/google-services.json`. The file must contain both
`in.krishi.krishi_ai` and `in.krishi.krishi_ai.field` clients for the
same Firebase project. Obtain the Android configuration from the project
owner for a fresh checkout. Without that file the app intentionally builds
for local accounts and guests. Never bundle a service account or commit
configuration, credentials, test identities or binaries.

From the repository root on a prepared Mac run

```sh
source mac_env.sh
export PATH="$PWD/artifacts/firebase-tools/node_modules/.bin:$PATH"
firebase login:list
firebase projects:list
(cd mobile && flutter pub get && flutter gen-l10n && flutter analyze && flutter test)
./verify_mac.sh
.venv/bin/python -m ml.flutter_check
(cd mobile && flutter test --dart-define=SHOTS=true test/shots_test.dart)
./build_mac.sh
```

Firebase CLI 16.0.1 was installed under artifacts/firebase-tools with
`npm install --prefix artifacts/firebase-tools firebase-tools@16.0.1`.
For an approved rule change, review firestore.rules and deploy only to
the dedicated project with

```sh
firebase deploy --only firestore:rules --project cropsentry-vtu-f36e8e7
```

Rules permit single-document owner reads and validated creates/updates
under profiles/{uid}. Listing, client deletion, other collections and
extra keys are denied. A project-scoped UID maps to a device-only SQLite
owner outside the local username namespace. Firebase manages its session.
The local password verifier and secure local session continue independently.

## Verification on December 30, 2026

- Live Firebase registration, wrong-password rejection, sign-in, owner
  reads and profile writes passed with two isolated temporary accounts.
  Cross-user read/write, anonymous read, listing, photo field and invalid
  radius returned HTTP 403. Temporary test documents and users were removed.
- The Galaxy A55 registered through explicit migration using a synthetic
  local member. The resulting account opened empty history. An independent
  client authenticated and verified the nickname, saved 5 km radius and
  light theme. Logout survived relaunch. A second physical handset was
  unavailable.
- The app accepted a password reset request. A separate Firebase-generated
  recovery link for the synthetic account changed its password. The old
  password was rejected and the new one worked on the phone. Inbox delivery
  was not tested. No real user password was changed.
- Verified both APKs against all eight mobile assets. The signed in-place
  Field install retained the original file inventory. The installed hash
  matched the verified APK. Standard Flutter tests passed (38), plus one
  layout test, 36 Python tests, 21 live Flutter/API cases and static analysis.
  Native comparisons covered 124 tensors and 202 decisions.
- Model training was unchanged. See [Demo.10 evidence](A55_DEMO10.md) for
  evaluation limits. This update did not repeat all camera, microphone,
  mapping or accessibility checks on hardware.
- On the final A55 build, airplane mode with Wi-Fi disabled restored the
  cached Firebase session. The isolated Android probe matched 242 decisions
  (202 panel plus 40 gallery), recorded zero UID traffic during inference
  and reopened 24 PDF pages in six languages. After logout the synthetic
  migration identity and document were removed. All 26 original files under
  no_backup remained, and SQLite integrity_check returned ok.

## Profile recovery and account isolation in the development branch

These checks apply to the source after Field 0.3.4+13. They do not change
the deployed Firestore rules or the preserved APK.

- Before migration, the app checks the saved profile while the local
  session is still open. If validation fails, correct the profile before
  retrying. No new cloud registration has started at that point.
- A profile save first looks up the existing member ID bound to the
  Firebase project and user. It checks the active UID again after SQLite
  returns. A mismatch stops the save without creating a local account.
  Sign in again with the intended identity before retrying.
- An existing authenticated session can start offline with a valid language
  marker. Older profiles may omit optional settings. Missing preferences
  use local defaults. Invalid types, unsupported languages or invalid radii
  require recovery from a valid online profile.
- A fresh sign-in validates the server fields before writing preferences.
  An invalid server snapshot stops entry. Do not clear device storage as a
  recovery step because local scan histories are stored there.

For isolated verification, run the following from the repository root.

```sh
(cd mobile && flutter test test/cloud_test.dart test/session_test.dart test/entry_test.dart)
```

These tests use in-memory SQLite and temporary preferences. They do not
prove deployed rules, real email delivery or cross-device synchronization.
