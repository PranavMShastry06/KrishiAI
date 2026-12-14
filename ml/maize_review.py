"""Reproduce the December 15 experimental MLD v1 visual review."""
import csv
import hashlib
import json
from pathlib import Path
from collections import Counter

from ml.similarity import signature

# Ambiguous symptoms, poor visibility, obvious repeats and mixed damage.
EXCLUDE = {5, 13, 14, 18, 22, 28, 32, 33, 34, 38, 43, 45, 56, 60, 62,
           66, 70, 74, 81, 94, 112, 115, 117, 118, 136, 143, 146, 151,
           174, 177, 179, 184, 189, 191, 196, 198, 203, 205, 206, 207, 210,
           216, 217, 220, 221, 224, 226, 228, 230, 236, 237, 239, 240, 241,
           247, 250, 253, 255, 256, 262}
LABELS = {'Fall_Armyworm': 'chewing', 'Healthy': 'healthy',
          'Leaf_Blight': 'non_insect', 'Gray_Spot': 'non_insect'}


def main():
    from .screen_maize import candidates
    rows = candidates()
    if hashlib.sha256(json.dumps(rows).encode()).hexdigest() != (
        "089ca43da2cb91e233fdf167543186e4864429f06fdde008f2acebec3e17fd8a"
    ):
        raise ValueError("Candidate list differs from visual review")
    if len(rows) != 263:
        raise ValueError("Review belongs to the pinned MLD collection only")
    kept = []
    signatures = []
    for i, row in enumerate(rows):
        if i in EXCLUDE:
            continue
        p = row["position"]
        if .57 <= p < .61 or .78 <= p < .82:
            continue  # gaps between contiguous blocks
        part = "train" if p < .57 else "val" if p < .78 else "test"
        sig = signature(row["path"])
        if any((sig ^ s).bit_count() <= 6 for s in signatures):
            continue
        signatures.append(sig)
        kept.append(dict(path=row["path"], sha256=row["sha256"],
                         label=LABELS[row["folder"]], split=part,
                         group=row["folder"] + "-" + part))
    print(Counter((r["split"], r["label"]) for r in kept))
    with Path("ml/maize.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, kept[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(kept)


if __name__ == "__main__":
    main()
