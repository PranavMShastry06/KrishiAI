# CropSentry

## Current private Android build

**Field 0.3.4+13** adds offline integrated pest management for supported
damage patterns. Start with the [three-report demo](docs/FIELD_DEMO.md).
The [treatment evidence register](docs/TREATMENT.md) documents which
references require independent confirmation and when the review expires.

On the release Mac, verify the private files before a demonstration.
Run this from the repository root.

```sh
(cd artifacts/release/CropSentry-v0.3.4-13 && shasum -a 256 -c SHA256SUMS)
.venv/bin/python -m ml.verify_migration --apk artifacts/release/CropSentry-v0.3.4-13/CropSentry-Field.apk
```

The first check covers the APK and its accompanying treatment notes.
The second checks the bundled model assets. Neither requires a phone.
The local release folder is intentionally excluded from Git.

## Earlier releases and account setup

[CropSentry 0.3.0+9 · Firebase setup and verified account migration](docs/FIREBASE.md). Use Cloud for email login or This phone for existing local accounts. Scans stay on the device.

[Demo.10 submission guide and current verification limits](docs/FINAL_ACCEPTANCE.md). The final candidate requires crop confirmation. See [Demo.10 Galaxy A55 results](docs/A55_DEMO10.md) for the tested Field build.

[Demo.9 installation and demonstration](docs/DEMO9.md) · [Crop routing results](docs/CROP_ROUTING.md). Capture first, then confirm the crop. Demo.9 and Demo.10 accounts are local. Guest mode retains the optional private server.

**AI-Based Detection of Insect-Related Crop Damage** is a private Android demonstration that suggests a possible cause from plant symptoms even when no insect is visible. Fresh installations default to on-device CPU inference. FastAPI remains an optional mode for Grad-CAM and shared history. A fresh clone contains no weights. See the [offline guide and acceptance checklist](docs/offline.md) before demonstrating on a phone.

| Crop | Local experimental model | Correct accepted / reviewed test | Correct damage alerts / damage examples |
|---|---|---:|---:|
| [Maize](docs/maize.md) | EfficientNet-B0 | 35/40 | 14/14 |
| [Rice](docs/rice-progress.md) | MobileNetV3 Small | 31/34 | 13/14 |
| [Soybean](docs/soy-progress.md) | EfficientNet-B0 with validation temperature scaling | 33/43 | 13/19 |
| [Tea](docs/TEA.md) | MobileNetV3 Small, single leaf on white paper | 62/85 | 13/22 |

**Tea is a plain-paper pilot.** It abstained on all 81 independent natural-background cases. Green mirid damage can trigger the same suggestion. Wheat remains unsupported.

**Soybean missed all 22 independent caterpillar cases** after rejection. Inspect leaves manually even after a healthy result. The [independent comparison](docs/soy-progress.md) explains why the 68.4% pilot result does not generalize.

These are offline results on screened panels. Index groups cannot guarantee independent farms. Soybean calibration was evaluated on a previously examined test panel. A symptom match suggests a possible pest and cannot confirm a species or justify treatment.

## Demo.10 on macOS and Android

See [hardware verification](docs/HARDWARE_VERIFICATION.md) for the Android decoder fix and device results.
Read [Mac setup](docs/MAC_SETUP.md) and [installation and field guide](docs/offline.md).
Use `./verify_mac.sh` for checks and `./build_mac.sh` for both private debug APKs.
[Evaluation charts](docs/evaluation.html) show coverage, damage recall, confusion
matrices and per-class metrics. See [API reference](docs/API.md) for optional server mode.

## Windows demonstration

Use [verify.bat](verify.bat) on the prepared laptop. Reserve [deploy.bat](deploy.bat) for the later phone acceptance phase. The local workflow uses the private APK and needs no server. For optional server mode, [setup.bat](setup.bat) installs Python packages, [start.bat](start.bat) runs the private API and [stop.bat](stop.bat) signals that instance to stop. Restore the checkpoints separately. See [setup and USB instructions](docs/demo.md).

- [Offline slide deck](docs/presentation.html) and [Mermaid diagrams](docs/diagrams.md)
- [Ten-minute script and 80 viva answers](docs/rehearsal.md)
- [Attributed samples](docs/demo-samples.md) and [verification report](docs/verification.md)

The private bundle opens at `artifacts/release/KrishiAI-v0.2.1-demo.10/START-HERE.txt`. Keep it local because the APK embeds the model graphs. The demo.2 through demo.9 bundles remain separate.

This build includes a zoomable area map using distances and bearings from Overpass results, illustrated onboarding, local history thumbnails, six-language voice commands and a page preview of the generated PDF. [Soybean sensitivity testing](docs/metrics/soy-robustness.json) records how lighting affected the small validation set. The existing maize, rice and soybean models are unchanged.

[Server scan storage and recovery](docs/SCAN_STORAGE.md) covers upload limits, privacy and failed saves.

History search accepts localized crop names, dates and scan IDs. Deleting via the API attempts to remove unshared managed files. Weather caches seven days of forecasts in memory for 15 minutes at the same rounded location. Shop lookup may send rounded coordinates to a second Overpass provider on failure.

For desktop export install onnx==1.24.0 and onnxruntime==1.32.0 in .venv. With the four checkpoints and credited gallery present run python -m ml.export_mobile. Graphs expect normalized RGB from ml.model.tensor in shape 1 x 3 x 224 x 224. Android handles decoding and quality checks. Grad-CAM requires FastAPI.

From the repository root with the existing Windows environment and verified local checkpoints, run

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Check http://127.0.0.1:8000/health for maize, rice, soybean and tea. Only server mode requires USB reverse forwarding or a trusted configured HTTPS server. Weather and maps need internet access. This demo has shared history and no user authentication. Keep the server private.

Read the [project report](docs/submission.md), [demo and setup](docs/demo.md), [architecture](docs/architecture.md), [dataset review](docs/review.md) and [recovery log](docs/progress.md).
