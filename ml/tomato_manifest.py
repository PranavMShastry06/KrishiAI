"""Inventory TLID originals locally. No archive label is promoted to training truth."""
from collections import Counter, defaultdict
from hashlib import file_digest, sha256
from io import BytesIO
import csv
import json
from pathlib import Path
from zipfile import ZipFile

from PIL import Image, ImageOps

ROOT = Path("datasets/tlid-review")


def inventory():
    """Quarantine every exact duplicate and candidate near pair for human review."""
    rows = []
    pixels = defaultdict(list)
    bands = defaultdict(list)
    signatures = []
    near = set()
    for entry in sorted(json.loads((ROOT/"files.json").read_text()), key=lambda x:x["filename"]):
        name = entry["filename"]
        if name not in {"0-Healthy.zip","1-Miner.zip","2-BacterialSpot.zip","3-PowderyMildew.zip"}:
            continue
        expected = entry["content_details"]["sha256_hash"]
        archive = ROOT/(expected+".zip")
        with archive.open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != expected:
                raise ValueError(name)
        with ZipFile(archive) as source:
            for member in source.infolist():
                if member.is_dir():
                    continue
                with Image.open(BytesIO(source.read(member))) as im:
                    rgb = ImageOps.exif_transpose(im).convert("RGB")
                key = sha256(str(rgb.size).encode()+rgb.tobytes()).hexdigest()
                idx = len(rows)
                pixels[key].append(idx)
                gray = rgb.convert("L").resize((9,8))
                sig = sum((gray.getpixel((x,y))>gray.getpixel((x+1,y))) << (8*y+x)
                          for y in range(8) for x in range(8))
                # Five disjoint bands guarantee a common band for up to four differing bits.
                for offset in range(0,64,13):
                    group = bands[offset,(sig>>offset)&8191]
                    for other in group:
                        if (sig^signatures[other]).bit_count() <= 4 and rows[other]["pixels"] != key:
                            near.update((idx,other))
                    group.append(idx)
                signatures.append(sig)
                rows.append(dict(source=name,member=member.filename,pixels=key,
                                 dhash=f"{sig:016x}",group="",eligible=False))
    if len(rows)!=9519:
        raise ValueError("Unexpected TLID inventory")
    for idx,row in enumerate(rows):
        matches = pixels[row["pixels"]]
        conflict = len({rows[i]["source"] for i in matches})>1
        row["gate"] = ("label_conflict" if conflict else "duplicate" if len(matches)>1
                       else "near_review" if idx in near else "needs_group_and_label_review")
    with (ROOT/"quarantine.csv").open("w",encoding="utf8",newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(Counter(row["gate"] for row in rows))


if __name__=="__main__":
    inventory()
