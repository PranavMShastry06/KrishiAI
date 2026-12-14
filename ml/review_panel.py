"""Local integrity, visual screening and conservative duplicate filtering."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from PIL import Image, ImageOps, ImageDraw
from ml.similarity import signature


def order(p):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)",p.as_posix())]


def inspect(crop):
    root = Path("datasets/soy-mh" if crop=="soybean" else "datasets/rice-panel")
    if crop == 'fresh':
        root = Path('datasets/soy-fresh')
    counts, exact, errors, candidates = Counter(), set(), {}, []
    distribution = Counter()
    folders = sorted(p for p in root.iterdir() if p.is_dir())
    if crop == 'soybean':
        folders.append(Path('datasets/soy-control/brown_spot'))
    for folder in folders:
        rows = []
        for path in sorted(folder.glob("*"), key=order):
            try:
                with Image.open(path) as im:
                    im.verify()
                with Image.open(path) as im:
                    rgb = ImageOps.exif_transpose(im).convert("RGB")
                    pix = hashlib.sha256(str(rgb.size).encode()+rgb.tobytes()).digest()
                counts[folder.name] += 1
                if pix in exact:
                    continue
                exact.add(pix)
                rows.append((path,signature(path)))
            except Exception as exc:
                errors[str(path)] = str(exc)
        distribution[folder.name] = len(rows)
        n = min(len(rows), 60 if crop=="soybean" else 54)
        for i in range(n):
            pos = i*len(rows)//n
            path,sig = rows[pos]
            if any((sig ^ other["signature"]).bit_count() <= 6 for other in candidates):
                continue
            candidates.append(dict(path=path.as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                                   signature=sig,position=pos/len(rows),folder=folder.name))
    print("Decoded",counts,"unique",distribution,"errors",len(errors))
    print(len(candidates),[(i,r["folder"]) for i,r in enumerate(candidates)
                           if not i or r["folder"]!=candidates[i-1]["folder"]])
    base = Path("artifacts") / crop
    base.mkdir(exist_ok=True)
    (base / "panel.json").write_text(json.dumps(dict(counts=counts,unique=distribution,errors=errors,rows=candidates)))
    for start in range(0,len(candidates),40):
        sheet = Image.new("RGB",(8*144,5*156),"white")
        draw = ImageDraw.Draw(sheet)
        for j,r in enumerate(candidates[start:start+40]):
            with Image.open(r["path"]) as im:
                im.draft("RGB",(260,260))
                thumb = ImageOps.exif_transpose(im)
                thumb.thumbnail((142,138))
                x,y = j%8*144,j//8*156
                sheet.paste(thumb,(x,y))
                draw.text((x,y+138),str(start+j),"black")
        sheet.save(base / f"{start}.jpg",quality=92)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("crop",choices=["soybean","rice","fresh"])
    inspect(parser.parse_args().crop)
