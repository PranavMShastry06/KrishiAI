# Recovery tracker

Baseline 5b8f2c2, v0.1.0-demo.2 preserved in artifacts/release/KrishiAI. Use git log --oneline --name-only 5b8f2c2..HEAD for milestone hashes and files. Full scope in MASTER_PLAN.md.

## December 26

No retraining. Historical HTTP replay in docs/metrics/http.json and README. Local checkpoints maize 704b02195ffc (35/40, 14/14 alerts), rice 9b2bb3273ed9 (31/34, 13/14), soybean eb38ffc51483-temperature-v1 (33/43, 13/19). Wheat has mixed hosts and visible insects. Tomato has four conflicting pixel matches and missing session IDs. Hold training.

Active work covers weather, provider failover and history. Next run .venv\Scripts\python -m unittest discover -s tests -v in isolation. Check Flutter analysis and tests, verify APK signature, then adb install -r and adb reverse tcp:8000 tcp:8000 with one authorized device. Check foreground activity and app logs. Preserve the existing database. Remaining scope includes independent data, offline export and parity, voice, reports, UI, device scenarios and release verification per MASTER_PLAN.md.
