"""Apply recorded visual review choices only to the exact reviewed thumbnails."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path


def pin(crop, expected, excluded, labels):
    path = Path("artifacts") / crop / "panel.json"
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("Recheck the contact sheets before changing the reviewed panel")
    chosen = []
    for i, row in enumerate(json.loads(path.read_text())["rows"]):
        p = row["position"]
        if i in excluded or .55 <= p < .59 or .76 <= p < .80:
            continue
        split = "train" if p < .55 else "val" if p < .76 else "test"
        key = row["folder"]
        chosen.append(dict(path=row["path"], sha256=row["sha256"], label=labels[key],
                           split=split, group=key+"-"+split))
    print(Counter((r["split"],r["label"]) for r in chosen))
    with Path(f"ml/{crop}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f,chosen[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(chosen)

