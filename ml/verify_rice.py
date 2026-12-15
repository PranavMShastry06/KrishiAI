"""Offline audit of the screened rice panel, without downloading or training."""
import csv
import hashlib
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

from ml.rice_inventory import CONTROLS, PESTS
from ml.similarity import signature


SOURCES = {
    "healthy": (PESTS, "Healthy"),
    "white_head": (PESTS, "White Head"),
    "dead_heart": (PESTS, "Dead Heart"),
    "blight": (CONTROLS, "Bacterial Leaf Blight"),
    "spot": (CONTROLS, "Brown Spot"),
    "healthy_control": (CONTROLS, "Healthy Leaf"),
}


def main():
    manifest = Path("ml/rice.csv")
    digest = hashlib.sha256(manifest.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "9b2bb3273ed94aca9a3fd593f5476047006505118abec69753008aab22d2f16d":
        raise ValueError("Rice review changed. Check labels, rights and groups again.")
    with manifest.open() as source:
        rows = list(csv.DictReader(source))
    signatures, seen, groups = [], set(), {}
    for archive in (PESTS, CONTROLS):
        path = Path("datasets") / (archive[-1] + ".zip")
        with path.open("rb") as source:
            if hashlib.file_digest(source, "sha256").hexdigest() != archive[-1]:
                raise ValueError(path)
        with ZipFile(path) as z:
            for row in rows:
                file = Path(row["path"])
                origin, label = SOURCES[file.parent.name]
                if origin != archive:
                    continue
                prefix = ("Stem Borer Infestation Dataset/Original Dataset"
                          if archive == PESTS else "Original Images")
                original = z.read(f"{prefix}/{label}/{file.name}")
                sha = hashlib.sha256(original).hexdigest()
                if (file.read_bytes() != original or sha != row["sha256"] or sha in seen
                        or groups.setdefault(row["group"], row["split"]) != row["split"]):
                    raise ValueError(file)
                seen.add(sha)
                signatures.append(signature(file))
    minimum = min((a ^ b).bit_count() for a, b in combinations(signatures, 2))
    if minimum <= 6 or len(seen) != len(rows):
        raise ValueError("Review missing or closely matching images")
    print(len(seen), "verified originals,", len(groups), "groups, minimum dHash distance", minimum)


if __name__ == "__main__":
    main()
