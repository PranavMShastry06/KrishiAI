"""Collapse rotations before making the unopened external review sheets."""
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import random

import numpy as np
from PIL import Image, ImageOps
from scipy.fft import dctn
from ml.soy_external import ROOT, OUT, SOURCE, INDIA, fetch
from ml.tea_audit import bits, pairs

LABELS = ["caterpillar","beetle","healthy"]
TARGET = {"caterpillar":"chewing","healthy":"healthy","beetle":"differential",
          "blight":"non_insect","septoria":"non_insect"}


def phash(image):
    freq = dctn(np.array(image.resize((32,32)),float), norm="ortho")[:8,:8]
    return bits(freq>np.median(freq))


def signatures(photo):
    rgb = ImageOps.exif_transpose(photo).convert("RGB")
    gray = rgb.convert("L")
    thumb = np.asarray(gray.resize((9,8)))
    # The central square excludes corner wedges in 45 degree rotations.
    small = gray.resize((96,96))
    circle = [phash(small.rotate(a,Image.Resampling.BILINEAR).crop((16,16,80,80)))
              for a in range(0,360,45)]
    return dict(phash=phash(gray),dhash=bits(thumb[:,:-1]>thumb[:,1:]),circle=circle,
                pixels=sha256(str(rgb.size).encode()+rgb.tobytes()).hexdigest())


def index(source):
    import pyarrow.parquet as pq
    brazil = source==SOURCE
    name = "BR" if brazil else "IN"
    metadata = defaultdict(set)
    if brazil:
        for page in Path("datasets/soy-review").glob("[0-9]-*.json"):
            for r in json.loads(page.read_text()):
                metadata[r["content_details"]["sha256_hash"]].add(int(page.name[0]))
    dest = OUT/(name+".jsonl")
    OUT.mkdir(exist_ok=True,parents=True)
    for shard,path in enumerate(fetch(source)):
        if dest.exists():
            continue
        tmp = dest.with_suffix(".tmp")
        with tmp.open("a" if shard else "w") as f:
            n = 0
            for batch in pq.ParquetFile(path).iter_batches(12):
                for row in batch.to_pylist():
                    data = row["image"]["bytes"]
                    sha = sha256(data).hexdigest()
                    k = row["label"]
                    if brazil and k not in metadata[sha]:
                        raise ValueError("Publisher digest or class mismatch")
                    label = LABELS[k] if brazil else {0:"blight",4:"septoria"}[k]
                    record = dict(id=f"{name}-{shard}-{n:04}",sha256=sha,label=label,
                                  shard=path.name,offset=n,source=name)
                    try:
                        with Image.open(BytesIO(data)) as im:
                            record.update(signatures(im))
                    except (OSError,ValueError,Image.DecompressionBombError):
                        record["invalid"]=True
                    f.write(json.dumps(record)+"\n")
                    n+=1
        print(path,n,flush=True)
    if not dest.exists():
        tmp.replace(dest)
    return [json.loads(line) for line in dest.read_text().splitlines()]


def groups(rows):
    """Connected components include matches bridged by a third rotation."""
    parent = {r["id"]:r["id"] for r in rows}

    def root(k):
        while k!=parent[k]:
            parent[k]=parent[parent[k]]
            k=parent[k]
        return k

    def join(a,b):
        a,b=root(a),root(b)
        parent[max(a,b)]=min(a,b)

    for a,b,*_ in pairs(rows):
        join(a,b)
    views = np.array([r["circle"] for r in rows],np.uint64)
    for i,r in enumerate(rows):
        for j in np.flatnonzero((np.bitwise_count(views[:i]^views[i,0])<=8).any(axis=1)):
            join(r["id"],rows[j]["id"])
    clusters = defaultdict(list)
    for r in rows:
        clusters[root(r["id"])].append(r)
    return clusters


def select(data):
    valid = [r for r in data if not r.get("invalid")]
    import csv
    prior = {}
    for csvfile in ("ml/soybean.csv","ml/soybean_fresh.csv"):
        with open(csvfile) as stream:
            for r in csv.DictReader(stream):
                prior[r["sha256"]] = r
    for key,r in prior.items():
        with Image.open(r["path"]) as im:
            valid.append(dict(id=key,source="MH",label="exclude",**signatures(im)))
    pool = []
    for key,batch in groups(valid).items():
        if len({r["label"] for r in batch})!=1 or batch[0]["source"]=="MH":
            continue
        row = min(batch,key=lambda r:r["sha256"])
        pool.append(dict(row,group=key,target=TARGET[row["label"]],split="external"))
    counts = dict(files=len(data),invalid=sum(int(r.get("invalid",False)) for r in data),
                  labels=Counter(r["label"] for r in data),
                  repeated=len(data)-len({r["sha256"] for r in data}),
                  eligible_groups=Counter(r["label"] for r in pool))
    print(counts)
    (OUT/"audit.json").write_text(json.dumps(counts,indent=2))
    random.Random(20261230).shuffle(pool)
    selected = []
    for label,n in [("caterpillar",100),("healthy",32),("blight",14),("septoria",18),("beetle",36)]:
        selected.extend([r for r in pool if r["label"]==label][:n])
    return selected


def extract(selected):
    import pyarrow.parquet as pq
    from ml.tea_review import sheets
    for shard in sorted({r["shard"] for r in selected}):
        wanted = {r["offset"]:r for r in selected if r["shard"]==shard}
        offset = 0
        for batch in pq.ParquetFile(ROOT/shard).iter_batches(12):
            for record in batch.to_pylist():
                if offset in wanted:
                    r = wanted[offset]
                    path = ROOT/(r["id"]+".jpg")
                    if not path.exists():
                        path.write_bytes(record["image"]["bytes"])
                    if sha256(path.read_bytes()).hexdigest()!=r["sha256"]:
                        raise ValueError("Changed photo")
                    r["path"]=path.as_posix()
                offset+=1
    sheets(selected,"soy-external",102)


if __name__=="__main__":
    extract(select(index(INDIA)+index(SOURCE)))
