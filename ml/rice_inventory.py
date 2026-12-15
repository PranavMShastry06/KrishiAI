"""Fetch rice archives with resumable transfers and publisher SHA256 verification."""
from collections import Counter
import hashlib
from pathlib import Path, PurePosixPath
import shutil
from zipfile import ZipFile

import requests

PESTS = ("hnfjs42d5g", "6f46fe33-4cbb-44d1-a149-61dd3fe4eec7", 1659355237,
         "33e02ed6bcc0c3f5816803e322e7e1272747af219fc14085505f52fd304b547b")
CONTROLS = ("kx9rx8p2mz", "fdab2bd9-ed8b-4156-8d96-0b5d8f18f4ed", 497906237,
            "3280cc176c2ee9f6ee4386e5728623fc7e8f9204b31c50f4ebb303edc52d9c83")


def _once(source):
    code, file_id, size, digest = source
    url = f"https://data.mendeley.com/public-files/datasets/{code}/files/{file_id}/file_downloaded"
    dest = Path("datasets") / (digest + ".zip")
    part = dest.with_suffix(".part")
    if not dest.exists():
        if shutil.disk_usage("datasets").free < 5_000_000_000:
            raise RuntimeError("Insufficient storage")
        start = part.stat().st_size if part.exists() else 0
        if start < size:
            with requests.get(url, stream=True, timeout=150,
                              headers={"Range":f"bytes={start}-"} if start else {}) as response:
                response.raise_for_status()
                if start and not response.headers.get("Content-Range","").startswith(f"bytes {start}-"):
                    raise ValueError("Server did not resume")
                if "json" in response.headers.get("Content-Type",""):
                    raise ValueError("No archive returned")
                with part.open("ab") as f:
                    for chunk in response.iter_content(1024*1024):
                        f.write(chunk)
    with (dest if dest.exists() else part).open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=digest:
            raise ValueError("Source checksum failed")
    if not dest.exists():
        part.rename(dest)
    with ZipFile(dest) as z:
        print(Counter(str(PurePosixPath(m.filename).parent) for m in z.infolist()).most_common(14))
    return dest


def fetch(source):
    import time
    for attempt in range(5):
        try:
            return _once(source)
        except requests.RequestException:
            if attempt == 4:
                raise
            time.sleep(2**attempt)


if __name__ == "__main__":
    for source in (CONTROLS, PESTS):
        fetch(source)
