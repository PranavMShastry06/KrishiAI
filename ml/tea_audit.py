"""Inventory original files privately, without trusting source filenames as identities."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image, ImageOps
from scipy.fft import dctn

from ml.tea_fetch import ROOT, check, files, snapshot

OUT = Path("artifacts/tea")


def records(key, path):
    if key == "B":
        with ZipFile(path) as archive:
            for name in sorted(archive.namelist()):
                if name.startswith("images/") and name.lower().endswith((".jpg", ".jpeg", ".png")):
                    yield name, name.split("/")[1], archive.read(name)
    else:
        import pyarrow.parquet as pq
        classes = snapshot(key)["cardData"]["dataset_info"]["features"][1]["dtype"]["class_label"]["names"]
        for batch in pq.ParquetFile(path).iter_batches(batch_size=16):
            for row in batch.to_pylist():
                image = row["image"]
                yield image["path"], classes[str(row["label"])], image["bytes"]


def bits(array):
    return int.from_bytes(np.packbits(array).tobytes(), "big")


def inspect(record):
    key, identifier, name, label, data = record
    row = dict(source=key, id=identifier, name=name, label=label, sha256=sha256(data).hexdigest())
    try:
        with Image.open(BytesIO(data)) as raw:
            raw.verify()
        with Image.open(BytesIO(data)) as raw:
            exif = raw.getexif()
            row.update(camera=str(exif.get(272, "")), time=str(exif.get(306, "")))
            rgb = ImageOps.exif_transpose(raw).convert("RGB")
            row.update(width=rgb.width, height=rgb.height,
                       pixels=sha256(str(rgb.size).encode()+rgb.tobytes()).hexdigest())
            gray = rgb.convert("L")
            thumb = np.asarray(gray.resize((9, 8)))
            freq = dctn(np.asarray(gray.resize((32, 32)), dtype=float), norm="ortho")[:8, :8]
            row.update(dhash=bits(thumb[:, :-1] > thumb[:, 1:]), phash=bits(freq > np.median(freq)))
            if key == "B":
                row["mean"] = np.asarray(rgb.resize((1, 1)))[0, 0].tolist()
    except (OSError, ValueError, Image.DecompressionBombError, SyntaxError) as exc:
        row["error"] = type(exc).__name__
        return row
    if key != "B":
        dest = ROOT / "originals" / (identifier + ".jpg")
        if not dest.exists():
            dest.write_bytes(data)
        if sha256(dest.read_bytes()).hexdigest() != row["sha256"]:
            raise ValueError(f"Changed extracted photo {identifier}")
        row["path"] = dest.as_posix()
    return row


def index(key, shard, path, item):
    check(path, item)
    dst = OUT / f"{key}{shard}.jsonl"
    if dst.exists():
        return
    (ROOT / "originals").mkdir(exist_ok=True, parents=True)
    OUT.mkdir(exist_ok=True, parents=True)
    tmp = dst.with_suffix(".tmp")
    with tmp.open("w") as stream, ThreadPoolExecutor(3) as pool:
        # Bound queued full-resolution JPEGs while reading large parquet row groups.
        batch = []
        def flush():
            for row in pool.map(inspect, batch):
                stream.write(json.dumps(row)+"\n")
            batch.clear()
        for i, (name, label, data) in enumerate(records(key, path)):
            batch.append((key, f"{key}{shard}-{i:05}", name, label, data))
            if len(batch) == 24:
                flush()
        flush()
    tmp.replace(dst)
    print(dst, i+1, flush=True)


def rows(key):
    return [json.loads(line) for p in sorted(OUT.glob(f"{key}[0-9].jsonl"))
            for line in p.read_text().splitlines()]


def pairs(data):
    """Exhaustive Hamming-radius comparisons, with bounded memory per block."""
    d, p = (np.array([r[h] for r in data], dtype=np.uint64) for h in ("dhash", "phash"))
    for i in range(len(data)):
        a = np.bitwise_count(d[i] ^ d[:i])
        b = np.bitwise_count(p[i] ^ p[:i])
        for j in np.flatnonzero((a <= 4) | (b <= 5)):
            yield data[i]["id"], data[j]["id"], int(a[j]), int(b[j])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("keys", nargs="?", default="ABC")
    parser.add_argument("--pairs", action="store_true")
    args = parser.parse_args()
    valid = []
    for key in args.keys:
        for i, (path, item) in enumerate(files(key)):
            if path.exists():
                index(key, i, path, item)
        data = rows(key)
        ok = [r for r in data if "error" not in r]
        valid.extend(ok)
        print(key, len(data), len(ok), Counter(r["label"] for r in ok),
              "repeated pixels", len(ok)-len({r["pixels"] for r in ok}), flush=True)
    if args.pairs:
        with (OUT / (args.keys+"-pairs.jsonl")).open("w") as f:
            for pair in pairs(valid):
                f.write(json.dumps(pair)+"\n")
