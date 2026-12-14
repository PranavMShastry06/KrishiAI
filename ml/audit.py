"""Inventory local files and split only explicitly reviewed originals."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path("datasets/raw")
OUT = Path("artifacts")
FIELDS = "path crop folder sha256 pixels label pest group approved".split()


def inventory():
    rows, errors = [], {}
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        try:
            with Image.open(path) as im:
                im.verify()
            with Image.open(path) as im:
                rgb = ImageOps.exif_transpose(im).convert("RGB")
                digest = hashlib.sha256(str(rgb.size).encode() + rgb.tobytes()).hexdigest()
            with path.open("rb") as f:
                sha = hashlib.file_digest(f, "sha256").hexdigest()
            rows.append(dict(path=path.as_posix(), crop=path.relative_to(ROOT).parts[0],
                             folder=path.parent.name, sha256=sha, pixels=digest))
        except Exception as exc:
            errors[str(path)] = str(exc)
    return rows, errors


def split(rows):
    groups, pixels, labels = {}, {}, {}
    result = []
    for row in rows:
        crop, label, pest, group = (row[k].strip() for k in ("crop", "label", "pest", "group"))
        if (not label or not group or crop not in ("rice", "maize", "soybean", "wheat")
                or bool(pest) == (label in ("healthy", "non_insect"))):
            raise ValueError(row["path"])
        key = crop, label
        if labels.setdefault(key, pest) != pest:
            raise ValueError("Conflicting pest mapping")
        if row["pixels"] in pixels:
            if pixels[row["pixels"]] != (key, group):
                raise ValueError("Resolve duplicate provenance before splitting")
            continue
        pixels[row["pixels"]] = key, group
        bucket = int(hashlib.sha256(group.encode()).hexdigest(), 16) % 100
        part = "train" if bucket < 70 else "val" if bucket < 85 else "test"
        groups.setdefault(key, set()).add(part)
        result.append(dict(row, label=label, pest=pest, split=part))
    for crop, label in groups:
        names = {k for c, k in groups if c == crop}
        if len(groups[crop, label]) != 3 or len(names) < 3 or not {"healthy","non_insect"} <= names:
            raise ValueError(f"Missing controls or independent groups for {crop}/{label}")
    return result


def prepare():
    rows, errors = inventory()
    OUT.mkdir(exist_ok=True)
    counts = Counter(r["pixels"] for r in rows)
    report = dict(images=len(rows), errors=errors,
                  distribution=Counter(f'{r["crop"]}/{r["folder"]}' for r in rows),
                  duplicates=[r["path"] for r in rows if counts[r["pixels"]] > 1])
    (OUT / "audit.json").write_text(json.dumps(report, indent=2))
    with (OUT / "inventory.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), "images,", len(errors), "unreadable files")
    review = Path("datasets/review.csv")
    if not review.exists():
        return []
    current = {r["path"]: r for r in rows}
    accepted = []
    with review.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["approved"] != "yes":
                continue
            if any(row[k] != v for k, v in current[row["path"]].items()):
                raise ValueError("Inventory changed, review again")
            accepted.append(row)
    data = split(accepted)
    (OUT / "split.json").write_text(json.dumps(data, indent=2))
    return data


if __name__ == "__main__":
    prepare()
