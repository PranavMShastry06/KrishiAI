# Recovery tracker

Baseline 5b8f2c2, v0.1.0-demo.2 preserved in artifacts/release/KrishiAI. Use git log --oneline --name-only 5b8f2c2..HEAD for milestone hashes and files. Full scope in MASTER_PLAN.md.

## December 26

No retraining. Historical HTTP replay in docs/metrics/http.json and README. Local checkpoints maize 704b02195ffc (35/40, 14/14 alerts), rice 9b2bb3273ed9 (31/34, 13/14), soybean eb38ffc51483-temperature-v1 (33/43, 13/19). Wheat has mixed hosts and visible insects. Tomato has four conflicting pixel matches and missing session IDs. Hold training.

Active work covers weather, provider failover and history. Next run .venv\Scripts\python -m unittest discover -s tests -v in isolation. Check Flutter analysis and tests, verify APK signature, then adb install -r and adb reverse tcp:8000 tcp:8000 with one authorized device. Check foreground activity and app logs. Preserve the existing database. Remaining scope includes independent data, offline export and parity, voice, reports, UI, device scenarios and release verification per MASTER_PLAN.md.

## December 26 verification update
4064838 recovery, 06e3f8c diagrams and talk, f629681 history cleanup, 78caced CPU exports, 48f08aa mobile. 17 backend tests, 14 Flutter widgets, services rerun and analysis passed. Real HTTP replay preserved all 117 outcomes by aggregate counts with 99 correct accepted and 18 uncertain. CPU parity on 27 gallery photos. One phone installed and opened the debug build. See docs/verification.md for boundaries.

Next run C:\Android\Sdk\platform-tools\adb.exe devices and start.bat on the prepared laptop, then verify a credited scan on the unlocked phone. Validate offline preprocessing and Android runtime separately. Master plan items remain open for additional crops, independent data, PDF generation, comparison, UI, hands-free voice and live provider QA.

## Demo.4 supersedes earlier phone actions
No device checks until explicitly requested. Base 21d14e6. Verify Java preprocessing with .venv\Scripts\python -m ml.verify_pixels. Integrate private ONNX assets, test and package locally. Preserve the demo.3 release.

## December 27 | Demo.4 verified
Base 21d14e6. ae66b7b scope, ea0e110 pixels, 278a85b deployment, 7f4c682 tomato, 8d1c655 Flutter, 40781f0 ONNX parity, 704cbc2 native runtime, cfc3fb2 docs, 82dddd8 tests. See git log --name-only for paths. Models unchanged. 20 Python, 17 widgets, 11 live Flutter tests and analysis passed. All 117 CPU decisions matched across frameworks. 27 exact RGB tensor matches. APK Android 0.1.1+2 private debug verified, 91 manifest files. Run verify.bat. Do not run deploy.bat until the phone phase. Prior device observations apply only to older releases.
Next improve embedded map interaction, speech routing and self-checks. Fourth crop blocked by label and grouping gaps. Preserve the current checkpoints and package. Real hardware and signing remain pending.

## December 29 | Mac environment restored
See [migration report](MIGRATION_REPORT.md) and [setup](MAC_SETUP.md).
Local CPU, ONNX, Flutter and debug assembly checks passed. GitHub push
blocked by HTTP 403. Resume by syncing main after authentication, then
reconcile the missing demo.5 bundle. Phone acceptance remains deferred.

## December 30 | Final laptop delivery
Verified local and remote c00e04c, 114 commits, clean Git integrity.
Recovered demo.5 from the verified Mac APK and original gallery. All 94
entries passed delivery.py verify. Keep this baseline unchanged. Next audit
training eligibility, strengthen runtime safety, test and assemble demo.6.

## December 30 | Demo.6 handoff

Base c00e04c. Recovery 48d19e0, audit 53e5ff6, backend 907b3e3, Flutter
3d5fd19, Android 4b46cd7, packaging 983b1de and documentation 14afe4f.
The local package is artifacts/release/KrishiAI-v0.1.3-demo.6. Start with
START-HERE.txt. All 104 entries passed independent checksum verification.
Do not rerun packaging over any existing delivery. The latest manifest
uses a standard two-space separator. Original demo.2 through .5 are intact.

Acceptance estimate uses 20 equally weighted checks. The 16 passed checks
are Git recovery, prior bundle recovery, dataset audit, three-model CPU
replay, ONNX parity, Java preprocessing, Java decisions, HTTP explanations,
persistence and cleanup, Flutter workflows, six locale catalogs, simulated
speech and consent, provider checks, two verified debug APKs, academic
materials and private package integrity. Four remain open, giving 80%
on this rubric. This is project readiness, separate from model accuracy.

1. Acquire a fourth verified damage panel with source groups and controls.
2. Obtain unseen soybean sites and freeze a prospective evaluation protocol.
3. Run the device checklist only after explicit authorization. Choose Field
   if the existing app was signed on Windows. Do not uninstall.
4. A production release needs authorized signing and redistribution rights.

Next research task is to obtain permissioned, plant/session-linked originals
and hard negatives. No external contact, phone operations, continuous
listening or paid services were used. Optional wake word and government
integrations remain future work. See docs/verification.md for measured results.

## December 30 | Tea qualification
Starting from synchronized ae69c85. Deadline for tea work is before Dec 31.
Use .venv/bin/python -m ml.tea_fetch to resume pinned AgML mirrors A, B, C.
Keep demo.6 and the original three deployments intact. Replace the wheat
selector only after tea passes the existing gates and independent evaluation.

## December 30 | Demo.7 scoped qualification

The first independent Assam transfer failed. The second model passed
validation and the grouped paper test using disjoint families. Independent
field generalization failed. The replacement is explicitly limited to
plain paper. Read TEA.md before reporting any result. See verification.md
for the 202-case parity checks. Original checkpoints and releases retained.
Current build command is ./build_mac.sh. Use python -m ml.package_demo
only with a fresh destination. Use python delivery.py verify to check it.

Resume with new garden-separated, single-leaf photos and expert-reviewed
green mirid, blister and mite controls. Keep the current thresholds frozen.
No phone steps until requested. See offline.md for future installation.

## December 30 | Soybean follow-up after tea

Recovered at 6803060 with a successful package preflight. Compare the
preserved calibrated soybean model against an experimental candidate.
Keep all external sources out of selection. Preserve current deployment
unless a strictly better, safe result is verified. Complete the permanent
demo.7 package after recording that decision.

Independent soybean comparison completed. The experimental eight-view
head produced a false pest alert on both MH regression and independent
data. Keep the signed-off original checkpoint. See soy-progress.md and
metrics/soy-external. Do not tune on this challenge. Future work requires
new labeled sites with same-site disease controls.

## Demo.7 sealed | December 30, 2026

Private release artifacts/release/KrishiAI-v0.1.4-demo.7 from d453d17.
All 136 entries verified, both debug signatures checked. Use python
delivery.py verify at repository root. Do not rerun assembly into this
directory. Demo.2 through demo.6 remain intact. Four selectors are
operational within demonstration scope. Independent field transfer failed
for tea and soybean. Next seek site-separated controls and damage photos
without tuning on the current challenges. Install only if requested later.

## December 30 | Demo.8 Android acceptance

The owner authorized a USB session. Demo.7 failed photo decoding on a
Galaxy A55. cd49049 fixed the zero divisor. cf7d970 added connected
regression coverage. Use Field 0.1.5+6 for the existing signing conflict.
The physical results, caveats and cleanup are in HARDWARE_VERIFICATION.md.
An installed build matched the desktop ONNX decisions on 202 panel files
and 40 overlapping cases. Phone tests covered the four gallery flows,
blank camera input, PDF, GPS, weather, supplier lookup, Maps, six menus,
speech playback, local history, temporary server history and Grad-CAM.
Recognition remains partial. No UI redesign. No training or weight changes.

Next, arrange a separate unplugged airplane-mode cold start and supervised
six-language speech and accessibility checks. Do not perform more device
work without a fresh request. Seek site-separated tea and soybean data
before proposing any replacement model.

The sealed folder is artifacts/release/KrishiAI-v0.1.5-demo.8.
Both bundle checks passed and all 137 hashes matched. Preserve every
release. The manifest digest is recorded in progress.md.

## Demo.9 priorities
Preserve Demo.8. First audit crop routing and run a quarantined candidate,
then partition local accounts, modernize farmer screens and services,
verify builds and seal a new private bundle. Before opening test results
require macro F1 >= .90 including abstentions, each recall >= .85,
>=95% rejection on at least 100 unsupported examples spanning five
crops and unrelated scenes, and >=.85 recall per independent crop source.
Missing evidence blocks deployment. Do not tune on held-out results.

## December 30 | Demo.9 laptop acceptance

Completed local profile, SQLite, secure session, guest copy, six-language
UI, photo-first confirmation, map filtering, weather and voice changes.
Reports and offline damage models remain available. See DEMO9.md and
CROP_ROUTING.md. The external trial failed. No automatic production routing.
Do not change thresholds using the challenge results. Future work needs
matched, site-separated cohorts with additional background controls.

The owner deferred phone tests. Next authorized hardware task is a
non-destructive Field upgrade from Demo.8. Verify account isolation,
secure session restart, repeated guest import, six-language speech,
PDF, maps, TalkBack, true airplane mode and the native replay.

### Sealed release

artifacts/release/KrishiAI-v0.2.0-demo.9 contains 155 verified files plus
the checksum manifest. Both APK signers match Demo.8. Do not overwrite.
No phone access or deployment during Demo.9. Check docs/progress.md for
the trusted manifest hash. Continue from the external routing failure and
the pending device checklist above.

## Final candidate
Retain Demo.9 gates. Compare frozen MobileNetV3 Small and EfficientNet-B0
on grouped training and validation only. Reserve observer-disjoint CC0
observations for a single evaluation after selection. No automatic routing
without independent source recall >=85% for every crop, macro F1 >=.90,
and rejection >=95% on at least 100 unrelated and unsupported controls.

## Demo.10 candidate
Selected EfficientNet on validation, then rejected it on the reserved
CC0 panel. No production or assisted crop routing. See CROP_ROUTING.md.
Two APKs rebuilt at version 0.2.1+8. All laptop suites passed. The
A55 was requested after the build. No device listed by adb. Next run
the checklist in FINAL_ACCEPTANCE.md when connected.

## Demo.10 Field · A55 acceptance · 2026-12-30
Supersedes the disconnected checkpoint. Installed 0.2.1+8 in place.
See [hardware evidence](A55_DEMO10.md) and [demo script](FINAL_ACCEPTANCE.md).
Use artifacts/release/KrishiAI-v0.2.1-demo.10-submission. Keep the original
candidate intact. Next rehearse using credited photos, then validate spoken
commands with fluent speakers. Preserve manual crop selection.

## CropSentry 0.3.0+9 · 2026-12-30
Live email authentication and default Firestore deployed on Spark.
See [setup, migration and acceptance](FIREBASE.md). The signed Field
update on the Galaxy A55 matches the package under
artifacts/release/CropSentry-v0.3.0-9. The preserved Demo.10 release
uses the previous local-only flow. Next verify actual recovery email
delivery with a consenting mailbox and repeat login on a second handset.
Do not enable billing or upload local histories.

## Field 0.3.3+12 | voice and results

The previous +11 in-place A55 update preserved the saved scan and history.
Its private replay compared Android ONNX with CPU ONNX and PyTorch.
All 629 decisions matched, including 112 early exits. Two blank controls
used different internal names for the same rejection. The saved maize
example failed similarity first and also failed the score gate. Legacy
rechecks use recompressed JPEGs and cannot recover original scores exactly.

Damage hits on the 202-image panel were maize 14/14, rice 13/14,
soybean 13/19 and tea 13/22. Independent checks found important gaps.
Of 20 PlantVillage northern leaf blight examples, 14 returned other damage
and six deferred. All 120 UCI rice disease photos deferred. Of 22 external
soybean caterpillar cases, 14 deferred and eight returned healthy.
All 81 external tea samples deferred, 80 for backing. Species-only
photographs are not symptom labels. These checks do not establish field
accuracy. Keep existing gates and require reviewed independent labels,
rights, grouped controls and validation before extending coverage.

Run flutter analyze and flutter test from mobile, then .venv/bin/python
-m ml.flutter_check from the root separately to avoid competing builds of
the SQLite native asset. Results were clean analysis, 45 local passes,
21 live passes and 38 Python passes. Checked 24 result layouts across
six languages with private Android replay records. Rejected scores use
decimals in Advanced details. Confidence describes class output only.

Built with KRISHI_SIBLING=1 flutter build apk --debug from mobile.
Private artifacts/release/CropSentry-v0.3.3-12 contains the APK, checksums,
private investigation and Flutter renders. Eight mobile assets verified.
Certificate matches +11. No new phone acceptance while ADB lists no device.
Next verify installed package and signer, install +12 in place with adb
install -r, confirm existing history, check microphone permission, stop,
retry, backgrounding, camera, gallery, scan, history, weather, shops and
result narration by speech. Capture both result states on the A55.

## Field 0.3.4+13 | 31 December 2026

[Offline treatment evidence and renewal](TREATMENT.md). All four crops have
IPM cards on matching completed damage. Only two species have conditional
Indian label entries. Recheck label and restriction evidence before April
2027. No model, account or database change.

Run flutter analyze and flutter test in mobile. From the root run
.venv/bin/python -m unittest discover -s tests and .venv/bin/python -m
ml.flutter_check separately. Clean analysis, 52 local Flutter passes,
21 live passes and 38 Python passes. Built in mobile with
KRISHI_SIBLING=1 flutter build apk --debug. Verified eight assets with
.venv/bin/python -m ml.verify_migration --apk and compared signer digests
before adb install --user 0 --no-incremental -r.

A55 installed hash matched the private APK under
artifacts/release/CropSentry-v0.3.4-13. All 33 scan record hashes matched.
Checked maize treatment and Android PDF preview text, uncertain rice
suppression and the locked yellow stem borer gate. Confirmation branches
tested in software only. No live local approval lookup, field trials or
spoken-language quality certification. Voice tests checked TTS payloads.

## 31 December 2026 | Source verification after Field +13

The last installed artifact remains 0.3.4+13. Development changes since
4364ebb cover profile ownership, migration, voice startup, translations,
accessible maps and forms, weather validation and IPM consistency. The
signed release folder and its eight assets passed verification unchanged.

Run these separately from the repository root after sourcing mac_env.sh.

```sh
(cd mobile && flutter analyze && flutter test --no-pub -r expanded)
.venv/bin/python -m unittest discover -s tests
.venv/bin/python -m ml.flutter_check
```

Analysis was clean. Local Flutter passed 76 with 22 opt-in skips. The
separate live run passed 21 against four loaded crops. Python passed 38.
The opt-in screenshot test was not run. Live API tests exercise FastAPI,
not Firebase or native speech services.

### Next acceptance pass

1. Keep +13 available. Give any future release candidate a distinct build
   number and compare signing certificates before an authorized update.
2. Check password masking during app switching and voice setup cancellation.
   Verify TalkBack reads the validation error and all shop map controls.
3. Restore an existing test member offline. Verify cloud settings on a
   second authorized device using a consenting account. Never use a
   production member to simulate a failed migration.
4. Follow the [treatment checks](TREATMENT.md) and [account recovery notes](FIREBASE.md).
   Keep confirmed-label testing on controlled fixtures.

## 31 December 2026 | Weather retry and location acceptance

Weather and supplier requests now share coordinate validation. The explicit
weather retry bypasses the 15-minute fresh cache. A failed refresh can
still use a same-location reading from today less than two hours old.
Repeated normal visits continue to use the fresh cache.

For the next authorized device build, use a test location without personal
addresses. Check the following using a controlled provider or test double.

1. Open Weather twice at the same location within 15 minutes. Expect one
   forecast request. Tap Retry and verify a second request.
2. Simulate a failed refresh. Confirm that the cached reading shows its
   original timestamp and the earlier-forecast warning.
3. Change the location and repeat the outage. Do not display the previous
   farm's forecast. Check both manual town selection and GPS.
4. Verify invalid GPS readings cannot reach weather or supplier providers.

Source verification completed with clean Flutter analysis, 78 local Flutter
passes, 21 separate live API passes and 52 Python passes. The local run
skipped 22 opt-in tests including the separately run live suite. No phone
update or screenshot run. The private +13 checksum and all eight bundled
assets still match. See [server storage checks](SCAN_STORAGE.md) for the
independent upload and history tests.

## 1 January 2027 | Release and model validation

From fd827b2, this batch adds archive validation, clearer deployment
outcomes, crop-specific checkpoint checks, localized history search and
spoken accessibility cues. Existing release files remain unchanged.

| Check | Observed result |
|---|---|
| Python unittest discovery | 74 passed |
| Flutter analysis | Clean |
| Local Flutter tests | 81 passed, 22 opt-in skips |
| Separate live Flutter run with FastAPI | 21 passed |
| Preserved release manifests | 14 passed |
| Field 0.3.4+13 model inventory | Eight verified assets |

Run the [Mac verification commands](MAC_SETUP.md) and
`.venv/bin/python -m ml.verify_migration` from the prepared checkout.
Desktop CPU decisions matched across PyTorch and ONNX on 40 maize,
34 rice, 43 soybean and 85 tea examples. This measures agreement between
runtimes. It does not measure field accuracy or establish Android parity
for a new build.

The deployment tests use mocked ADB responses. No new APK was installed.
On the next authorized candidate, check TalkBack for confidence, speech
state and waiting messages. Search an existing history using a translated
crop name plus a date. Apply a conflicting filter, verify the empty state
and clear both controls. A rejected entry must not match a pest term only
present in its raw scores. Use private fixtures for these checks.
