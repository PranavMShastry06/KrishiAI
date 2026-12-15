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

From the repository root with the existing Windows environment and verified local checkpoints, run

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Check http://127.0.0.1:8000/health for maize, rice and soybean. The Android debug build at `mobile/build/app/outputs/flutter-apk/app-debug.apk` requires USB reverse forwarding or a trusted configured HTTPS server. Weather and maps need internet access. This demo has shared history and no user authentication. Keep the server private.

Read the [project report](docs/submission.md), [demo and setup](docs/demo.md), [architecture](docs/architecture.md), [dataset review](docs/review.md) and [recovery log](docs/progress.md).
