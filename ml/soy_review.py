"""Inspect public soybean v1 files, sampling without importing derivatives into training."""
import hashlib
import json
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps
import requests

URL = "https://data.mendeley.com/public-api/datasets/bycbh73438"
ROOT = Path("datasets/soy-review")
ROOT.mkdir(exist_ok=True)
client = requests.Session()
client.headers["Accept"] = "application/vnd.mendeley-public-dataset.1+json"


def listing(cache, endpoint, **params):
    path = ROOT / (cache + ".json")
    if not path.exists():
        response = client.get(URL + endpoint, params=params, timeout=50)
        response.raise_for_status()
        items = response.json()
        if not isinstance(items, list):
            raise ValueError("Unexpected public listing")
        path.write_text(json.dumps(items))
    return json.loads(path.read_text())


def main():
    sheet = Image.new("RGB", (900, 600), "white")
    draw = ImageDraw.Draw(sheet)
    for i, folder in enumerate(listing("folders", "/folders/1")):
        entries = {}
        for start in range(0, 5000, 1000):
            batch = listing(f"{i}-{start}", "/files", folder_id=folder["id"], version=1,
                            **{"$start": start, "$limit": 1000})
            for item in batch:
                entries[item["id"]] = item
            if len(batch) < 1000:
                break
        items = list(entries.values())
        print(folder["name"], len(items), [r["filename"] for r in items[:5]],
              len({r["content_details"]["sha256_hash"] for r in items}), flush=True)
        for j in range(6):
            item = items[len(items)*j//6]
            info = item["content_details"]
            sha = info["sha256_hash"]
            if len(bytes.fromhex(sha)) != 32 or info["size"] > 6_000_000:
                raise ValueError("Review source first")
            path = ROOT / (sha + ".jpg")
            if not path.exists():
                response = client.get(info["download_url"], timeout=60)
                response.raise_for_status()
                if hashlib.sha256(response.content).hexdigest() != sha:
                    raise ValueError("Checksum failed")
                path.write_bytes(response.content)
            if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
                raise ValueError("Cached sample changed")
            with Image.open(path) as im:
                thumb = ImageOps.exif_transpose(im)
                thumb.thumbnail((148, 160))
                sheet.paste(thumb, (150*j, 200*i))
                draw.text((150*j, 200*i+162), folder["name"], "black")
        sheet.save(ROOT / "review.jpg", quality=93)


if __name__ == "__main__":
    main()
