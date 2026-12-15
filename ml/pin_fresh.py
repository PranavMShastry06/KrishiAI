"""Reserve independently sampled rows for the second evaluation, excluding old test rows."""
import csv
import hashlib
import json
from pathlib import Path
from collections import Counter


def main():
    with Path("ml/soybean.csv").open() as f:
        initial = list(csv.DictReader(f))
    rows = [r for r in initial if r["split"] != "test"]
    original = json.loads(Path("artifacts/soybean/panel.json").read_text())["rows"]
    new = Path("artifacts/fresh/panel.json")
    if hashlib.sha256(new.read_bytes()).hexdigest() != "8532d0176794f80d8a3ab4a44bcf0428985b4d898b5781aa69c25ddbe5936f60":
        raise ValueError("Visual review changed")
    keep = {0,2,5,6,7,8,10,16,17,18,20,21,22,23,25,28,29,30,32,
            36,37,38,42,43,44,45,46,49,50,51,53,
            55,56,57,62,63,64,69,71,75,79,80,81}
    for i, row in enumerate(json.loads(new.read_text())["rows"]):
        if i not in keep:
            continue
        if any(row["sha256"]==r["sha256"] or (row["signature"]^r["signature"]).bit_count()<=6
               for r in original):
            continue
        label = row["folder"] if row["folder"] != "rust" else "non_insect"
        rows.append(dict(path=row["path"],sha256=row["sha256"],label=label,
                         split="test",group="new-"+row["folder"]))
    print(Counter((r["split"],r["label"]) for r in rows))
    with Path("ml/soybean_fresh.csv").open("w",newline="") as f:
        writer = csv.DictWriter(f,rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
