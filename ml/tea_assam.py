"""Infer Assam families from fixed block offsets and check sibling agreement."""
from collections import Counter, defaultdict
from io import BytesIO
import json
import re
from zipfile import ZipFile

import numpy as np
from PIL import Image

from ml.tea_audit import OUT, ROOT, files, rows, pairs
from ml.tea_review import B, LABELS, sheets


def family(r):
    number = int(re.search(r"(\d+)\.jpg$",r["name"]).group(1))
    block, index = divmod(number-1, 1500)
    return f'B-{r["label"]}-{index+1:04}', block


def verify():
    """Compare upright with opposite rotations and vertical flip at 32 px."""
    groups = defaultdict(dict)
    for r in rows("B"):
        if "error" not in r:
            key, block = family(r)
            if block in groups[key]:
                raise ValueError("Ambiguous block")
            groups[key][block] = r
    if len(groups) != 9000:
        raise ValueError("Incomplete family inventory")
    metrics = {}
    with ZipFile(next(files("B"))[0]) as z:
        def read(r):
            with Image.open(BytesIO(z.read(r["name"]))) as im:
                return np.asarray(im.resize((32,32)),dtype=float)
        for key,g in groups.items():
            if not {2,3,4,7} <= g.keys():
                continue
            a,b,x,y = [read(g[i]) for i in (2,3,4,7)]
            err = lambda im: float(np.abs(x-im).mean())
            metrics[key] = [min(err(np.rot90(a,k)) for k in (1,3)),
                            min(err(np.rot90(b,k)) for k in (1,3)),err(y[::-1])]
    (OUT/"siblings.json").write_text(json.dumps(metrics))
    print(Counter(len(g) for g in groups.values()))
    print(np.percentile(list(metrics.values()),[0,50,95,99,100],axis=0))




def representatives():
    import csv
    data = rows("B")
    development = {r["id"] for r in csv.DictReader((OUT/"development.csv").open())}
    excluded = set()
    lookup = {r["id"]: family(r)[0] for r in data}
    with (OUT/"AB-pairs.jsonl").open() as stream:
        for line in stream:
            if line.startswith('["B') and '"A' in line:
                b,a,*_ = json.loads(line)
                if a in development:
                    excluded.add(lookup[b])
    errors = json.loads((OUT/"siblings.json").read_text())
    pool = [r for r in data if family(r)[1]==4 and max(errors.get(family(r)[0],[999])) < 1]
    # Plain upright silhouettes frequently collide under dHash. Also quarantine
    # both ends of pHash flags across all upright views, then require no flags
    # of either kind among actual test examples.
    flagged = {rid for a,b,_,p in pairs(pool) if p<=5 for rid in (a,b)}
    print("cross families",len(excluded),"pHash exclusions",len(flagged))
    return [dict(r,group=family(r)[0],target=LABELS[B[r["label"]]],split="test")
            for r in pool if family(r)[0] not in excluded and r["id"] not in flagged]


def choose(pool, sizes, seed):
    import random
    rng = random.Random(seed)
    rng.shuffle(pool)
    selected = []
    for label,n in zip(B,sizes,strict=True):
        for r in pool:
            if r["label"]!=label:
                continue
            if any((r["dhash"]^q["dhash"]).bit_count()<=4 or
                   (r["phash"]^q["phash"]).bit_count()<=5 for q in selected):
                continue
            selected.append(r)
            n -= 1
            if not n:
                break
        if n:
            raise ValueError("Too few separated families")
    with ZipFile(next(files("B"))[0]) as z:
        for r in selected:
            path = ROOT/"originals"/(r["id"]+".jpg")
            if not path.exists():
                path.write_bytes(z.read(r["name"]))
            r["path"] = path.as_posix()
    return selected


def external():
    return choose(representatives(),[45,35,10,10,10,10],20261230)


DROP_B = {0,6,16,17,18,22,24,30,38,43,44,70,83,86,89,91,104,107,119}


if __name__ == "__main__":
    from ml.tea_review import manifest
    verify()
    data = external()
    sheets(data,"assam",80)
    manifest(data,DROP_B,OUT/"assam.csv")
