"""Restore only the hash-pinned MH pilot rows. Never cache signed URLs."""
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
from pathlib import Path
import time

import requests

from ml.soy_mh import DATASET, fetch


def restore(manifest):
    with manifest.open() as source:
        pending = {int(Path(row["path"]).stem): row for row in csv.DictReader(source)}
    for i, row in list(pending.items()):
        path = Path(row["path"])
        if path.exists():
            if hashlib.sha256(path.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError(path)
            del pending[i]
    with requests.Session() as client, ThreadPoolExecutor(max_workers=2) as pool:
        while pending:
            start = min(pending)
            last = max(i for i in pending if i < start + 16)
            for attempt in range(3):
                reply = client.get("https://datasets-server.huggingface.co/rows",
                    params=dict(dataset=DATASET,config="default",split="train",
                                offset=start,length=last-start+1),timeout=60)
                if reply.status_code != 429:
                    break
                time.sleep(65)
            reply.raise_for_status()
            entries = {r["row_idx"]:r["row"]["image"]["src"] for r in reply.json()["rows"]}
            ids = [i for i in pending if i<=last]
            list(pool.map(fetch, [(Path(pending[i]["path"]),entries[i]) for i in ids]))
            for i in ids:
                row = pending.pop(i)
                if hashlib.sha256(Path(row["path"]).read_bytes()).hexdigest()!=row["sha256"]:
                    raise ValueError(row["path"])


if __name__ == "__main__":
    for manifest in sorted(Path("ml").glob("soybean*.csv")):
        restore(manifest)
