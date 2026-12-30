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

## Separate species challenge and laboratory chain

Ran `.venv/bin/python -m ml.crop_external` with the frozen graph. The
[iNaturalist observation API](https://api.inaturalist.org/v1/observations)
provided 270 distinct CC BY images across ten research-grade taxon labels.
One observation per observer per taxon. Each attribution, photo URL,
source ID and digest stays with the private index under artifacts/final/external.
The saved index fixes the sample locally. A fresh API query can change it.
These community labels can include whole plants, fruit and other views.
They are a stress test rather than expert-reviewed damage annotations.

| Reference | Correct crop or rejection | Count |
|---|---:|---:|
| Maize | 0 | 32 |
| Rice | 14 | 18 |
| Soybean | 7 | 14 |
| Tea | 0 | 30 |
| Five other plant species | 39 | 160 |
| Pigeons | 6 | 16 |

21/94 supported cases routed correctly. 45/176 unsupported cases rejected.
[Rows by taxon](metrics/crop-external.json) use columns maize, rice,
soybean, tea and reject. These failures disqualify automatic use. Keep
this set out of further tuning. More tuning on the existing backgrounds
would not resolve missing independent evidence.

Ran `.venv/bin/python -m ml.crop_replay`. On the original 202-image panel
the calibrated PyTorch and ONNX probabilities agreed within absolute
0.00002 and all crop decisions matched. Only the corresponding crop
graph was evaluated for each accepted, correctly routed case.
The laptop-only sequence completed 162 cases and got 161 correct.
[Chain matrices](metrics/crop-chain.json) use the listed label order
with an additional rejection column. No fifth graph is shipped.

[Visualize external errors by species](routing.html). Regenerate with `.venv/bin/python -m ml.routing_chart`.

## Demo.10 · Why the router stays disabled

A diagnostic discarded all but the upper and lower two rows of each
32 × 32 RGB thumbnail. An Extra Trees classifier using only mean colour
and standard deviation achieved 77.8% balanced accuracy on the grouped
validation split. Borders can contain plant material. The result supports
a shortcut risk without proving the mechanism. Tea contributed 603 of
859 training cases. Balanced sampling alone cannot create missing views.

Using the original reviewed groups, seed 72, training-only flipped,
colour-jittered centre crops, normalized frozen features, inverse-frequency
sampling, cosine scheduling and validation early stopping, the new heads
were compared on 253 validation images. Temperature scaling and a
training-centroid similarity floor accompany the 0.90 probability gate.

| Frozen trunk | Validation macro F1 | Coverage |
|---|---:|---:|
| MobileNetV3 Small | .943 | 94.1% |
| EfficientNet-B0 | .972 | 91.3% |

Only the validation winner was evaluated on the reserved panel. The
[observation API](https://api.inaturalist.org/v1/observations) supplied 143
new research-grade CC0 images with distinct observers. Earlier challenge
observer IDs, observation IDs and hashes did not overlap. A difference
hash screen filtered close images within this sample. The source platform
was shared with the previous challenge. These are downloaded community
observations with uneven support and no verified field-session metadata.

| Reference | Maize | Rice | Soybean | Tea | Reject |
|---|---:|---:|---:|---:|---:|
| Maize | 0 | 8 | 0 | 0 | 12 |
| Rice | 0 | 1 | 0 | 0 | 2 |
| Soybean | 0 | 0 | 4 | 0 | 4 |
| Tea | 0 | 0 | 2 | 0 | 4 |
| Unsupported | 0 | 4 | 21 | 0 | 81 |

The winner recognized 5/37 supported observations, rejected 81/106
unsupported ones and accepted 40/143 overall. Only 5/40 accepted labels
were right. Counting correct rejections gives 86/143 correct outcomes.
Mean decode and feature time was 10.13 ms per image in batches on MPS.
The trunk and head total 4,012,672 parameters. No Android speed is inferred.
The extra rejection gate cannot restore missing maize or tea recall.
The observed panel is now regression data only. No assisted suggestions,
ONNX deployment or automatic routing were authorized by these results.

Commands on the prepared checkout were:
```bash
.venv/bin/python -m ml.final_panel
.venv/bin/python -m ml.router_compare
.venv/bin/python -c 'from ml.router_compare import evaluate_reserved; evaluate_reserved()'
```

See [validation metrics](metrics/router-comparison.json) and
[reserved metrics](metrics/router-reserved.json). Backbones are keyed
by donor checkpoint, rice for MobileNet and maize for EfficientNet.
