# Tea damage study | 30 December 2026

This is secondary analysis of published photographs. We collected no field
images. All three original releases specify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The [acquisition code](../ml/tea_fetch.py) pins Project-AgML revisions,
verifies the dataset card and LFS SHA-256, and keeps raw bytes local.

* A, Alam et al., [teaLeafBD v4](https://data.mendeley.com/datasets/744vznw5k2/4),
  [paper](https://doi.org/10.1016/j.dib.2025.111769). Bangladesh, photographed
  against paper. Source-reviewed Helopeltis, healthy and blight, algal or
  spider mite controls. Green mirid excluded as an ambiguous insect differential.
* B, Megha Gupta, [CS-D v1](https://data.mendeley.com/datasets/94fzcdz8gz/1),
  [paper](https://doi.org/10.1016/j.dib.2025.112251). Assam, seven gardens.
  Source reports 9,000 originals expanded to 81,000. Processing includes
  rotations, shifts, flips and filtering. Hold out the whole source.
* C, S. H. Chowdhury et al., [field v1](https://data.mendeley.com/datasets/3x42rbj8yv/1),
  [paper](https://doi.org/10.1016/j.dib.2026.113356). Bangladesh, natural
  backgrounds. Reserve for a separate domain shift check.

## Protocol before training

Target a single tea leaf on a plain light backing. Infer possible tea
mosquito bug damage from puncture-like marks. No species confirmation.
Screen thumbnails before scoring. Preserve source labels and keep mite
examples in the competing class, never as insect positives. Exclude both
ends of within-A dHash distance ≤4 or pHash distance ≤5. Seed 20261230.
Train on June 7–8 and select on April 26 across cameras. No plant IDs,
so date separation cannot guarantee different plants or gardens.
Use no B or C pictures for fitting or selecting the first candidate.
Exclude external matches to development photos. Do not count transformed
siblings as independent observations. Exclude ambiguous families from
the decision panel. Record limitations of any inferred grouping.

Compare frozen ImageNet encoders with balanced heads. Fit temperature,
centroid similarity and confidence rejection on development data only.
Use the existing secondary crop gates. Require raw validation and external
macro F1 ≥0.70, zero accepted pest alerts on controls, correct accepted
damage ≥50% of damage, and correct among accepted ≥85%. Report coverage
and control errors even for failed candidates. Never tune on a scored
external panel or treat one background as validation for another.

## Second study, limited to light paper

The first independent transfer failed on blister blight, a missing
competing label. Retire all 120 first-study Assam families including
excluded views. Reinitialize both encoders from ImageNet. Add Assam
training controls, healthy and puncture rows. Reserve Assam indices
1101–1500 for a new grouped test, 801–1050 for validation and 1–750 for
training, with gaps. No fit or calibration on this new test. Test grouping
can establish different inferred families, not different gardens. This
test measures within-source operation. C remains the independently collected
external challenge. No unrestricted field or garden-generalization claim.

Reject off-domain images before inference using 60 border points. At least
45 must have all RGB channels ≥135 and spread ≤50. This cannot verify leaf
identity. Count all rejections in the denominator. Choose by validation
gates, accepted damage recall, coverage and mobile cost before testing.
Retain the same numeric thresholds for the new grouped paper test. Report
the independent C results separately regardless of backing rejections.

## What the mirrors contained

| Source | Decoded files | Observed source labels | Byte repeats beyond first |
|---|---:|---|---:|
| A | 5,278 | Helopeltis 607, healthy 935, green mirid 1,282, gray blight 1,013, brown blight 508, algal leaf spot 418, red spider 515 | 1 |
| B | 80,329 | Healthy 12,829. Tea mosquito bug, blister blight, brown blight, red rust and red spider mite 13,500 each | 0 |
| C | 2,500 | Helopeltis 675, healthy 650, blight 555, red rust 620 | 788 |

No unreadable images or exact pixel matches across collections. C contains
two pixel groups with conflicting labels. Its 2,500 files represent only
1,712 distinct pixel images. We quarantined 1,428 C rows including perceptual
matches. [Inventory](metrics/tea/inventory.json) lists mirror checksums
and counts. Source access used [A](https://huggingface.co/datasets/Project-AgML/teaLeafBD_disease_classification),
[B](https://huggingface.co/datasets/Project-AgML/CS-D_tea_leaf_disease_classification)
and [C](https://huggingface.co/datasets/Project-AgML/tea_leaf_disease_classification_bangladesh_2).
Original listings supplied attribution. Direct archive requests returned HTTP 403.

B filenames use blocks of 1,500 per label. Match by class and one-based
position modulo 1,500. For each of 9,000 groups we compared the upright
view (6001–7500) to the inverse rotations and vertical flip. Worst mean
absolute RGB difference at 32×32 was below 0.24 on a 0–255 scale. 8,329
groups had nine files and 671 healthy groups had eight. Count one processed
view per family. No raw-camera claim. Hash flags are screening candidates.
The standardized upright silhouette causes millions of dHash collisions.
Quarantine every family matching A development, remove both endpoints of
upright pHash matches, then require zero dHash or pHash flags among the
final 859 records. A flag count cannot establish the number of leaves.

Source-reviewed labels were retained after visual screening, without
independent entomologist confirmation. We excluded unclear marks, mixed
subjects, tiny views and conflicting symptoms. Thumbnail screening cannot
exclude small insects or all label errors. No segmentation or pest detection
was used. Camera, lighting, background and leaf size may predict the source
or label. The screened subset may be easier than routine photography.

## Results

A alone supplied 452 training and 128 validation rows from 803 shortlisted.
Its MobileNet candidate beat EfficientNet on validation F1, 0.899 vs 0.836.
On [101 external B cases](metrics/tea/assam.json) A-only MobileNet got
81/101 raw, F1 0.783, 53 correct among 62 accepted and 17/34 correct
damage alerts. Two accepted blister blight alerts failed the gate.
The replacement below is a separate trial including B during development.

| Second study split | Punctures | Healthy | Competing | Total |
|---|---:|---:|---:|---:|
| Train | 149 | 208 | 246 | 603 |
| Validate | 40 | 55 | 76 | 171 |
| Grouped paper test | 22 | 31 | 32 | 85 |
| External field challenge | 30 | 25 | 26 | 81 |

Retained 279 of 318 newly screened B representatives, plus 580 A.
Frozen ImageNet encoders used MPS for feature extraction, CPU AdamW for
the balanced head, cosine learning rate, best-epoch saves and patience 8.
Five training views include the original with four randomly transformed
views. Validation uses one. Seed 20261230. The deployed temperature is 2,
folded into the last linear layer. Validation negative log likelihood fell
from 0.5672 to 0.3621. Require maximum centroid cosine ≥0.74555457 and
top score ≥0.92308719 using full precision metadata. A calibration score
does not estimate field prevalence or species certainty.

| CPU validation with paper check | Raw F1 | Damage accepted correctly | Correct / accepted | False alerts | Checkpoint MB | Median forward ms |
|---|---:|---:|---:|---:|---:|---:|
| EfficientNet-B0 | 0.8821 | 18/40 | 74/76 | 0 | 16.36 | 69.3 |
| MobileNetV3 Small | 0.8835 | 24/40 | 104/108 | 0 | 6.22 | 22.8 |

Only MobileNet passed the complete validation policy. Its [grouped test](metrics/tea/mixed/grouped.json)
had 84/85 correct before rejection, macro precision 0.9899, recall 0.9892
and F1 0.9894. Raw matrix in table order is [[22,0,0],[0,30,1],[0,0,32]].
Coverage 63/85 (74.1%), accepted accuracy 62/63 (98.4%), correct damage
alerts 13/22 (59.1%), zero alerts on 63 controls. One healthy leaf was
called non-insect. [Charts](evaluation.html) include deferrals as misses.
The ONNX graph is 6,195,682 bytes. Median Mac ORT inference was 1.87 ms.
Mobile latency is unknown. Grad-CAM is available via FastAPI.

**External field performance failed.** We kept 81 of 120 C thumbnails.
[Raw accuracy](metrics/tea/mixed/field.json) was 69/81 with macro precision
0.8611, recall 0.8537 and F1 0.8529. Matrix [[25,4,1],[2,23,0],[2,3,21]].
Four controls had raw pest labels. The paper guard rejected 80. The
remaining image failed model rejection. Even [model gates alone](metrics/tea/mixed/field_model_only.json)
accepted zero. Both HTTP and desktop ONNX deferred all 81, giving 0/30
accepted damage recall and undefined accepted accuracy. This rules out
claiming natural-background support. Never lower cutoffs on this panel.

On a separate [green mirid challenge](metrics/tea/challenge.json), 29 of
40 A images were retained. Desktop ONNX suggested the target in 10, HTTP
in 9 after JPEG re-encoding. These are misleading at species level. This
insect differential is separate from the healthy and non-insect controls.
Use the [TNAU tea guidance](https://agritech.tnau.ac.in/crop_protection/tea/tea_1.html)
for the symptom description. Inspect tender leaves and seek local expert
confirmation before action. Blister blight and green mirid injury can look
similar. Do not infer a treatment from the score.

## Reproduction in the prepared checkout

Use source ./mac_env.sh and source .venv/bin/activate. For a new audit
install pyarrow 27.0.0 in the virtual environment. The tools below write
only private source and working files. Use a separate checkout for a fresh
training run. Preserve reviewed manifests, cached weights and releases.

```sh
python -m ml.tea_fetch
python -m ml.tea_audit A --pairs
python -m ml.tea_audit AB --pairs
python -m ml.tea_audit ABC --pairs
python -m ml.tea_inventory
python -m ml.tea_review
python -m ml.tea_assam
python -m ml.tea_train
python -m ml.tea_eval
python -m ml.tea_mixed
python -c 'from ml.tea_mixed import train; train()'
python -m ml.tea_release
python -m ml.tea_field
python -c 'from ml.tea_field import stress, diagnostic; stress(); diagnostic()'
```

The original local installation used python -m ml.tea_release --deploy
after passing the grouped test. It refuses to overwrite tea.pt. After
installing approved weights, generate the credited gallery and export
only the new graph. Preserve earlier graph hashes. Use python -m ml.demo_samples
--folder demo7-samples, then python -c 'from ml.export_mobile import export; export("tea")'.
Run python -c 'from ml.tea_field import replay; replay()' for the two challenges.
Use ./verify_mac.sh and the separate live tests in MAC_SETUP.md. New accelerator
runs may differ numerically. Require new evidence before replacement.
