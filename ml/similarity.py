"""Flag similar originals for review. Never infer labels or delete files."""
import csv
from collections import defaultdict
from PIL import Image, ImageOps
from ml.audit import OUT


def signature(path):
    with Image.open(path) as image:
        gray = ImageOps.exif_transpose(image).convert("L").resize((9,8))
        return sum((gray.getpixel((x,y)) > gray.getpixel((x+1,y))) << (9*y+x)
                   for y in range(8) for x in range(8))


def main():
    # Five disjoint bands guarantee one shared band for distance <= 4.
    buckets = defaultdict(list)
    seen = set()
    total = 0
    with (OUT / "inventory.csv").open(encoding="utf-8-sig") as src, \
            (OUT / "similar.csv").open("w", newline="", encoding="utf-8") as dst:
        writer = csv.writer(dst)
        writer.writerow(["first","second","distance"])
        for row in csv.DictReader(src):
            if row["pixels"] in seen:
                continue
            seen.add(row["pixels"])
            path = row["path"]
            sig = signature(path)
            candidates = set()
            for shift in range(0,72,15):
                band = (shift, (sig >> shift) & 32767)
                candidates.update(buckets[band])
                buckets[band].append((sig,path))
            for other, name in sorted(candidates):
                distance = (other ^ sig).bit_count()
                if distance <= 4:
                    writer.writerow([name,path,distance])
                    total += 1
    print(total, "candidate pairs")


if __name__ == "__main__":
    main()
