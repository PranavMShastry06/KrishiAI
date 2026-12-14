# Experimental maize model, December 15

Source and rights are recorded in [review](review.md). This pilot uses the publisher's CC BY 4.0 fall armyworm attribution as a weak label. It does not assert expert confirmation. Gray spot and leaf blight are non-insect controls. A healthy prediction means resemblance to healthy examples. Other insects, mechanical tears and mixed causes are untested. Restrict use to local demonstrations.

## Reproduction from the repository root

Use Python 3.11, the existing .venv and pinned CPU dependencies. Run python -m ml.fetch if MLD is missing. The public archive fingerprint is in review.md. Use the committed hashes in ml/maize.csv for training. For an optional audit of review selection run ml.audit, ml.similarity, ml.screen_maize and ml.maize_review in that order with python -m. The final command checks a pinned list before reproducing the manifest.

263 spaced candidates were visually screened on thumbnail sheets. Ambiguous symptoms, repeats and unclear controls were excluded. Adjacent filename ranges were assigned to one partition per folder with two gaps of four percent each. Duplicate SHA256 and RGB pixels were removed and retained difference hashes differ by more than six bits. These precautions do not establish independent plants, farms or sessions. Plain backgrounds, shadows, framing and label-specific capture conditions can inflate scores. Only the reviewed subset is assessed. No independent field generalization claim is justified.

| Label | Training | Validation | Test |
|---|---:|---:|---:|
| chewing | 38 | 11 | 14 |
| healthy | 42 | 10 | 15 |
| non_insect | 35 | 9 | 11 |

1. Run python -m ml.pilot. This uses frozen ImageNet backbones sequentially on two CPU threads. Preprocessing uses EXIF, RGB, 224x224 and ImageNet normalization. Each training image has one additional augmented view. Feature batches of four, weighted cross entropy, AdamW and classifier batches of 16 are used. Each epoch is resumable with patience six. Validation macro F1 selects the model with preference for lower latency then size within 0.02 of the best.
2. Run python -m ml.evaluate_pilot after selection. This evaluates the held-out rows and installs the experimental checkpoint to artifacts/maize.pt on a passing run. Do not use the test score to tune a replacement. Reserve new independent data for future claims.
3. Restart uvicorn as in [demo](demo.md). Check /health for maize. Run python -m ml.verify_api for a private HTTP check.

Caches are local in artifacts/pilot-704b02195ffc. Resume with the same code, dependencies and manifest. Use a new run directory if transforms or training parameters change. Never publish checkpoints or images.

## Measurements

| Architecture | Best epoch / total | Validation accuracy | Macro F1 | Median forward ms | Checkpoint bytes |
|---|---:|---:|---:|---:|---:|
| MobileNetV3 Small | 1 / 7 | 28/30 | 0.9312 | 42.44 | 6224542 |
| EfficientNet-B0 | 4 / 10 | 29/30 | 0.9645 | 104.91 | 16357925 |

Latency is 12 warm single-image forwards on this laptop, excluding preprocessing, Grad-CAM and HTTP. See the adjacent metrics JSON for precision, recall, F1 and matrices in label order. On the 40 screened same-source test images EfficientNet had 40 correct top labels. Macro precision, recall and F1 were each 1.0 before abstention. This small convenience sample overrepresents clear symptoms. Full-resolution inspection of the 14 chewing test images showed holes or missing tissue with no obvious insect. All 14 were correctly classified. This cannot distinguish fall armyworm from other chewing insects.

With softmax >= 0.70 and cosine similarity to the closest training centroid >= 0.48599 (validation fifth percentile), 35/40 were accepted and five deferred in offline evaluation. All 35 accepted labels matched the source. Neither measure is calibrated risk. Non-crop and unrelated-photo detection is heuristic.
