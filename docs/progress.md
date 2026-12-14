# December 14 audit and plan for December 17
- [x] Clean main at 60ed1a9. FastAPI stores validated uploads and SQLite history. Prediction pending, health hardcoded. CPU torch installed. Flutter available, adb absent from PATH.
- [ ] Audit and group reviewed originals. Four empty raw folders block real training.
- [ ] Train and independently evaluate two architectures, connect inference and explanations.
- [ ] Build localized Android capture, reports, speech and field tools.
- [ ] Verify APK on phone and rehearse demo.

## Implementation log
- f22fc1c planning and e1c78d9 audit pushed. Local audit returned zero images. Source triage in review.md remains provisional.
- 24e1e18 added model and inference paths. Three tests passed including both architecture shapes. Training rice exited with no approved originals. No field metrics or model files.
- Added isolated route coverage. Four tests passed in the full suite including pending uploads across four crops, history, deletion and invalid image handling. No phone listed by adb.
- Flutter 3.50.3 Android toolchain detected. Added six ARB locales, crop selection, upload, reports, voice and location tools. Replaced deprecated speech locale argument. flutter analyze --no-pub clean and flutter test --no-pub passed the English onboarding to rice capture flow. Hardware, live providers, translated copy and deployed explanations still need validation.
- Verified Mendeley maize archive. 1996 decodable images, 1933 unique and 28 additional similarity candidates. Pending provenance review. Initial APK attempt failed because sdkmanager split the NDK identifier. Direct installation started.
- Six locale navigation tests passed including all four crop labels. Static analysis clean. Android debug network policy limits unencrypted traffic to loopback for the USB demo.
- Five Python tests passed. The loopback HTTP test sent multipart images for all four crops, verified pending status and history, and rejected an unsupported crop.
