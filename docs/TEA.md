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
