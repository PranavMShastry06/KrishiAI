"""Extract only original rice folders, never materializing supplied augmentations."""
from collections import Counter
from pathlib import Path, PurePosixPath
from zipfile import ZipFile
from ml.rice_inventory import fetch, PESTS, CONTROLS


def main():
    mapping = {"Healthy":"healthy", "White Head":"white_head", "Dead Heart":"dead_heart",
               "Bacterial Leaf Blight":"blight", "Brown Spot":"spot", "Healthy Leaf":"healthy_control"}
    counts = Counter()
    for src in [PESTS, CONTROLS]:
        with ZipFile(fetch(src)) as archive:
            for m in archive.infolist():
                name = PurePosixPath(m.filename)
                if src == PESTS and "Original Dataset" not in name.parts:
                    continue
                if m.is_dir() or name.suffix.lower() not in (".jpg",".jpeg",".png",".webp"):
                    continue
                label = mapping.get(name.parent.name)
                if not label or ":" in name.name or "\\" in name.name:
                    continue
                if m.file_size > 20_000_000:
                    raise ValueError("Unexpectedly large photo")
                target = Path("datasets/rice-panel") / label / name.name
                target.parent.mkdir(exist_ok=True,parents=True)
                data = archive.read(m)
                if target.exists():
                    if target.read_bytes() != data:
                        raise ValueError(f"Existing file differs {target}")
                else:
                    with target.open("xb") as f:
                        f.write(data)
                counts[label] += 1
    print(counts, flush=True)


if __name__ == "__main__":
    main()
