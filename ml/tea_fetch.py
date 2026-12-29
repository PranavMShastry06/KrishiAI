"""Resumable public AgML snapshots. Keep both source metadata and bytes private."""
import concurrent.futures as futures
import hashlib
import json
from pathlib import Path
import shutil
import time

import requests

ROOT = Path("datasets/tea")
SOURCES = {
    "A": ("teaLeafBD_disease_classification", "068914a550e65791dcb488e4ef9a828d710bff3c"),
    "B": ("CS-D_tea_leaf_disease_classification", "2f9f045c9d6a5ccb4e1b50b20c70999249196cd6"),
    "C": ("tea_leaf_disease_classification_bangladesh_2", "cb677887ee7b52ee0b084e7a2e3dc8cd3ec989fd"),
}


def snapshot(key):
    name, rev = SOURCES[key]
    cache = ROOT / (name + ".json")
    if not cache.exists():
        r = requests.get(f"https://huggingface.co/api/datasets/Project-AgML/{name}/revision/{rev}?blobs=true", timeout=60)
        r.raise_for_status()
        cache.write_text(json.dumps(r.json()))
    meta = json.loads(cache.read_text())
    if meta["sha"] != rev or meta["id"] != "Project-AgML/" + name or meta["cardData"]["license"] != "cc-by-4.0":
        raise ValueError(key)
    return meta


def files(key):
    meta = snapshot(key)
    for item in meta["siblings"]:
        if "lfs" in item:
            yield ROOT/key/Path(item["rfilename"]).name, item


def check(path, item):
    with path.open("rb") as f:
        if path.stat().st_size != item["size"] or hashlib.file_digest(f, "sha256").hexdigest() != item["lfs"]["sha256"]:
            raise ValueError(f"Integrity failure {path}")


def download(path, item, key, *, source=None):
    if path.exists():
        check(path, item)
        return
    name, rev = source or SOURCES[key]
    url = f"https://huggingface.co/datasets/Project-AgML/{name}/resolve/{rev}/{item['rfilename']}"
    chunks = path.with_suffix(".parts")
    chunks.mkdir(parents=True, exist_ok=True)
    size = item["size"]
    step = 16 * 1024**2

    def retrieve(start):
        stop = min(size, start + step)
        part = chunks / str(start)
        for attempt in range(6):
            offset = start + (part.stat().st_size if part.exists() else 0)
            if offset == stop:
                return part
            try:
                with requests.get(url, headers={"Range": f"bytes={offset}-{stop-1}"},
                                  timeout=(25, 100), stream=True) as reply:
                    reply.raise_for_status()
                    if reply.headers.get("Content-Range") != f"bytes {offset}-{stop-1}/{size}":
                        raise ValueError("Range mismatch")
                    with part.open("ab") as out:
                        for chunk in reply.iter_content(256*1024):
                            out.write(chunk)
                if part.stat().st_size == stop-start:
                    return part
            except requests.RequestException as error:
                print(key, start, type(error).__name__, flush=True)
            time.sleep(2**attempt)
        raise IOError(f"Incomplete range {start}")

    free = shutil.disk_usage(path.parent).free
    print(path, size, "free", free, flush=True)
    if free < size*2 + 6*1024**3:
        raise OSError("Insufficient storage")
    with futures.ThreadPoolExecutor(6) as pool:
        parts = list(pool.map(retrieve, range(0, size, step)))
    temp = path.with_suffix(".assembling")
    with temp.open("wb") as out:
        for part in parts:
            with part.open("rb") as src:
                shutil.copyfileobj(src, out)
    check(temp, item)
    temp.rename(path)
    for part in parts:
        part.unlink()
    print("verified", path, flush=True)


if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True, parents=True)
    failed = []
    for key in SOURCES:
        try:
            for path, item in files(key):
                download(path, item, key)
        except (OSError, ValueError) as exc:
            failed.append((key, type(exc).__name__))
    if failed:
        raise SystemExit(str(failed))
