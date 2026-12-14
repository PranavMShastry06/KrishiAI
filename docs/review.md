# Review protocol
Source links in dataset_sources.md. Publisher claims only, December 14. No Indian field validation.
- Rice, Bangladesh, CC BY 4.0. 2096 originals (1106 healthy, 439 dead heart, 551 white head). Exclude 14672 derivatives. Symptoms support a stem borer group at most. Need other damage controls.
- Maize, Bangladesh, CC BY 4.0. 1996 including 525 fall armyworm, 427 healthy, 489 blight and 555 gray spot. Inspect whether larvae are visible.
- Soybean, CC BY 4.0. 6410 including rotations (3309 lagarta, 2205 Diabrotica speciosa, 896 healthy). Verify location and local applicability. Exclude uncertain lineage.
- Wheat catalog reports 9330 across 21 classes. Resolve upstream rights, location and specific damage labels before use. ICAR record unverified.

Run python -m ml.audit from root after extraction under datasets/raw/<crop>. Inspect artifacts/audit.json and copy inventory.csv once to datasets/review.csv. Preserve attribution and licence records. Review each original visually and verify cause with an expert. Exclude visible insects, derivatives, ambiguous labels and unknown provenance. Group related frames, near copies and same field sessions with a common global group ID. Automated hashes catch identical pixels only.
Set label to healthy, non_insect or a verified damage symptom. Fill pest only for insect symptoms. Set approved to yes only after rights, location, identity, originality and group checks. Rerun audit. Stable hash allocation targets 70/15/15 and rejects missing class coverage. Check split.json for site bias and group overlap before fitting.
