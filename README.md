# Krishi AI

A private Android demonstration of crop damage recognition from a photo, including cases with no visible insect. The phone requires a reachable FastAPI server. Check GET /models on that server for availability. A fresh clone has no weights.

| Crop | Local experimental model | Correct accepted / reviewed test | Correct damage alerts / damage examples |
|---|---|---:|---:|
| [Maize](docs/maize.md) | EfficientNet-B0 | 35/40 | 14/14 |
| [Rice](docs/rice-progress.md) | MobileNetV3 Small | 31/34 | 13/14 |
| [Soybean](docs/soy-progress.md) | EfficientNet-B0 with validation temperature scaling | 33/43 | 13/19 |
| [Wheat](docs/secondary.md) | Unavailable | n/a | n/a |

These are offline results on screened panels. Index groups cannot guarantee independent farms. Soybean calibration was evaluated on a previously examined test panel. A symptom match suggests a possible pest and cannot confirm a species or justify treatment.

Start with the [demo and setup](docs/demo.md), [architecture](docs/architecture.md), [dataset review](docs/review.md) and [recovery log](docs/progress.md).
