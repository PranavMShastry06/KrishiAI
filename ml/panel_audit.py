"""Read-only audit of loose photographs and the deployed review panels."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from PIL import Image, ImageOps
from ml.pilot import crop_panel


def fingerprint(photo):
    # Include dimensions so two differently shaped arrays cannot share a byte stream.
    rgb = ImageOps.exif_transpose(photo).convert("RGB")
    pixels = sha256(str(rgb.size).encode() + rgb.tobytes()).hexdigest()
    gray = rgb.convert("L").resize((9, 8))
    dhash = sum((gray.getpixel((x, y)) > gray.getpixel((x+1, y))) << (8*y+x)
                for y in range(8) for x in range(8))
    return pixels, dhash


def main():
    images, errors = {}, []
    for path in sorted(Path("datasets").rglob("*")):
        if path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            continue
        try:
            with Image.open(path) as photo:
                images[path.as_posix()] = fingerprint(photo)
        except (OSError, ValueError, Image.DecompressionBombError):
            errors.append(path.as_posix())
    summary = dict(decoded=len(images), unreadable=len(errors),
                   repeated_pixels=len(images)-len({p for p, _ in images.values()}))
    flags = []
    for name in ("maize", "rice", "soybean_fresh", "tea"):
        rows = crop_panel(name.removesuffix("_fresh"))
        counts = Counter()
        for a, b in combinations(rows, 2):
            p, x = images[a["path"]]
            q, y = images[b["path"]]
            distance = (x ^ y).bit_count()
            if p != q and distance > 4:
                continue
            kind = "exact" if p == q else "similar"
            counts[kind] += 1
            counts["cross_split"] += a["split"] != b["split"]
            counts["different_labels"] += a["label"] != b["label"]
            flags.append([name, a["path"], b["path"], distance, kind])
        summary[name] = dict(rows=len(rows), pairs=counts,
                             classes=Counter(r["label"] for r in rows),
                             splits=Counter(r["split"] for r in rows))
    # Paths remain private. Similarity is a review trigger, never an automatic relabel.
    Path("artifacts/panel-flags.json").write_text(json.dumps(dict(errors=errors, pairs=flags)))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
