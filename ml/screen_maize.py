"""Regenerate local-only review sheets from the audited MLD archive."""
import csv
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw


def candidates():
    with open("artifacts/inventory.csv", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    with open("artifacts/similar.csv", encoding="utf-8-sig") as f:
        bad = {r["second"] for r in csv.DictReader(f)}
    seen = set()
    out = []
    for folder, step in [("Fall_Armyworm", 6), ("Healthy", 5),
                         ("Gray_Spot", 12), ("Leaf_Blight", 11)]:
        source = sorted([r for r in rows if r["folder"] == folder and
                         r["path"].startswith("datasets/raw/maize/3myfctrgk3/")],
                        key=lambda r: int(Path(r["path"]).stem.split("_")[-1]))
        for i, r in enumerate(source):
            if i % step or r["pixels"] in seen or r["path"] in bad:
                continue
            seen.add(r["pixels"])
            out.append(dict(r, position=i/len(source)))
    return out


def render():
    rows = candidates()
    for start in range(0, len(rows), 48):
        sheet = Image.new("RGB", (8*132, 6*137), "white")
        draw = ImageDraw.Draw(sheet)
        for j, r in enumerate(rows[start:start+48]):
            with Image.open(r["path"]) as im:
                thumb = ImageOps.exif_transpose(im)
                thumb.thumbnail((130, 120))
                x, y = (j % 8)*132, (j // 8)*137
                sheet.paste(thumb, (x, y))
                draw.text((x, y+120), str(start+j), "black")
        sheet.save(f"artifacts/sheet{start}.jpg", quality=92)


if __name__ == "__main__":
    render()
