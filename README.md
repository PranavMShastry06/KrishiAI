# Krishi AI

A private Android demonstration of crop damage recognition from a photo, including cases with no visible insect. The phone requires a reachable FastAPI server. Check GET /models on that server for availability. A fresh clone has no weights.

| Crop | Local experimental model | Correct accepted / reviewed test | Correct damage alerts / damage examples |
|---|---|---:|---:|
| [Maize](docs/maize.md) | EfficientNet-B0 | 35/40 | 14/14 |
| [Rice](docs/rice-progress.md) | MobileNetV3 Small | 31/34 | 13/14 |
| [Soybean](docs/soy-progress.md) | EfficientNet-B0 with validation temperature scaling | 33/43 | 13/19 |
| [Wheat](docs/secondary.md) | Unavailable | n/a | n/a |

These are offline results on screened panels. Index groups cannot guarantee independent farms. Soybean calibration was evaluated on a previously examined test panel. A symptom match suggests a possible pest and cannot confirm a species or justify treatment.

## Run the local demonstration

On the prepared Windows laptop, connect an authorized Android phone by USB and double-click [start.bat](start.bat). Keep its window open. Run [stop.bat](stop.bat) when finished. [setup.bat](setup.bat) installs pinned Python dependencies on another Windows PC. Checkpoints must be restored separately. See [setup and USB instructions](docs/demo.md).

- [Offline slide deck](docs/presentation.html) and [Mermaid diagrams](docs/diagrams.md)
- [Five-minute walkthrough and 50 viva answers](docs/rehearsal.md)
- [Attributed samples](docs/demo-samples.md) and [verification report](docs/verification.md)

The locally assembled submission opens at `artifacts/release/KrishiAI-v0.1.0-demo.3/START-HERE.txt`. The previous package remains under artifacts/release/KrishiAI. Generated files stay outside Git.

History search accepts localized crop names, dates and scan IDs. Deleting via the API attempts to remove unshared managed files. Weather caches seven days of forecasts in memory for 15 minutes at the same rounded location. Shop lookup may send rounded coordinates to a second Overpass provider on failure.

For optional desktop export install onnx==1.24.0 and onnxruntime==1.32.0 in .venv. With the three checkpoints and credited gallery present run python -m ml.export_mobile. Graphs expect normalized RGB from ml.model.tensor in shape 1 x 3 x 224 x 224. They exclude decoding, photo quality checks and Grad-CAM. Android still needs FastAPI.

From the repository root with the existing Windows environment and verified local checkpoints, run

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Check http://127.0.0.1:8000/health for maize, rice and soybean. The Android debug build at `mobile/build/app/outputs/flutter-apk/app-debug.apk` requires USB reverse forwarding or a trusted configured HTTPS server. Weather and maps need internet access. This demo has shared history and no user authentication. Keep the server private.

Read the [project report](docs/submission.md), [demo and setup](docs/demo.md), [architecture](docs/architecture.md), [dataset review](docs/review.md) and [recovery log](docs/progress.md).
