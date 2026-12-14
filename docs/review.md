# Review protocol
Source links in dataset_sources.md. Publisher claims only, December 14. No Indian field validation.
- Rice, Bangladesh, CC BY 4.0. 2096 originals (1106 healthy, 439 dead heart, 551 white head). Exclude 14672 derivatives. Symptoms support a stem borer group at most. Need other damage controls.
- Maize, Bangladesh, CC BY 4.0. 1996 including 525 fall armyworm, 427 healthy, 489 blight and 555 gray spot. Inspect whether larvae are visible.
- Soybean, CC BY 4.0. 6410 including rotations (3309 lagarta, 2205 Diabrotica speciosa, 896 healthy). Verify location and local applicability. Exclude uncertain lineage.
- Wheat catalog reports 9330 across 21 classes. Resolve upstream rights, location and specific damage labels before use. ICAR record unverified.

Run python -m ml.audit from root after extraction under datasets/raw/<crop>. Inspect artifacts/audit.json and copy inventory.csv once to datasets/review.csv. Preserve attribution and licence records. Review each original visually and verify cause with an expert. Exclude visible insects, derivatives, ambiguous labels and unknown provenance. Group related frames, near copies and same field sessions with a common global group ID. Automated hashes catch identical pixels only.
Set label to healthy, non_insect or a verified damage symptom. Fill pest only for insect symptoms. Set approved to yes only after rights, location, identity, originality and group checks. Rerun audit. Stable hash allocation targets 70/15/15 and rejects missing class coverage. Check split.json for site bias and group overlap before fitting.

## Local verification on December 14
Run python -m ml.fetch for small public root ZIPs, then python -m ml.audit and python -m ml.similarity. Check artifacts/similar.csv manually. Difference hashes flag candidates within four bits and can miss crops, rotations and other changes. Never assume unflagged photos are independent.

Maize dataset.zip from Faruk Ahmed, MLD, version 1, DOI 10.17632/3myfctrgk3.1, CC BY 4.0. SHA256 f15846ec615e6239ea9e282beb0b5506edfec1fb19975dad01df4a5942d1633f matched. All 1996 decoded, folder counts match above. 1933 unique files by both bytes and RGB pixels. Healthy has 364 unique images. Perceptual screening flagged 28 additional candidate pairs across classes for review. Stored dimensions are 256x192 for 1995 images and 256x256 for one, below the reported resolution. Spot inspection of Fall_Armyworm 1, 10, 250 and 525 showed holes or missing edges without obvious insects. Plain backgrounds, repeat frames and lack of independent field metadata limit generalization. No automatic approvals.

The 1,659,355,237-byte rice archive exceeds the small fetcher's default size. Soybean has no root files in the listing. Neither has been locally validated.
