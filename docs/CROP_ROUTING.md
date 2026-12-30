# Automatic routing experiment · excluded from Demo.9

The intended path is photo → quality check → crop recognition → farmer
confirmation or correction → one of four existing damage models.
The released path still requires manual crop selection. Never rank the
damage models against one another.

Run `.venv/bin/python -m ml.crop_trial` on the prepared Mac. The grouped
reviewed panels in maize.md, rice-progress.md, soy-progress.md and TEA.md
supply healthy and damaged cases. The original manifests, downloaded
research images and attribution remain authoritative. No personal field
collection. SHA-256 and group checks passed. A 256-bit difference hash
screen found zero cross-group collisions at distance <=10. This cannot
rule out shared farms, session effects or background shortcuts.

| Crop | Train | Validation | Test | Separate challenge correct |
|---|---:|---:|---:|---:|
| Maize | 115 | 30 | 40 | unavailable |
| Rice | 95 | 38 | 34 | unavailable |
| Soybean | 46 | 14 | 43 | 48/69 |
| Tea | 603 | 171 | 85 | 1/81 |

A frozen MobileNetV3 Small trunk extracted MPS features. A fresh four-class
linear head used balanced sampling, seed 91, early stopping and validation
temperature 0.75. The private trial checkpoint and ONNX are outside
artifacts/mobile. CPU median 1.43 ms, 3,720,655 bytes. Maximum absolute
test logit discrepancy 0.000072. Raw parity alone cannot authorize use.

All 202 familiar panel cases matched (per-class precision and recall 1.0).
Only 49/150 separate cases matched. Of 100 byte-distinct TLID tomato
controls from the [existing CC BY review](wheat-review.md), 76 were
called tea and 24 rejected. Three flat tensors abstained. No training
on disputed tomato labels. The trial fails the predefined external and
rejection gates in EXECUTION_TRACKER.md. The source imbalance and plain
backing are plausible confounders. Missing independent maize/rice,
unrelated scenes and additional unsupported crops remain blockers.
Do not tune on these challenges. Acquire site-separated captures with
comparable backgrounds across species before another trial.
[Confusion matrices and per-crop results](metrics/crop-trial.json).
