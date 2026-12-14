"""Inspect a few illustrations by HTTP Range, verifying CRC without full extraction."""
from collections import Counter
import hashlib
from io import BytesIO
from pathlib import Path, PurePosixPath
import struct
from zipfile import ZipFile
import zlib
import requests
from PIL import Image, ImageOps, ImageDraw

URL = "https://khaos.uma.es/isidros-opendata/dataset/208da07a-33ae-437f-be08-6ca24216ede0/resource/e7600ee6-a301-44fe-8716-9b16c9fb243f/download/wheatdisease_v1.0.zip"
TOTAL = 1815428379
ROOT = Path("datasets/wheat-review")
ROOT.mkdir(parents=True, exist_ok=True)
session = requests.Session()


def block(start, length):
    with session.get(URL, headers={"Range":f"bytes={start}-{start+length-1}"},
                     timeout=45, stream=True) as response:
        expected = f"bytes {start}-{start+length-1}/{TOTAL}"
        if response.status_code != 206 or response.headers.get("Content-Range") != expected:
            raise ValueError("Catalog ZIP changed or range unavailable")
        return response.content


def main():
    size = 4194304
    index = ROOT / "index.bin"
    if not index.exists():
        index.write_bytes(block(TOTAL-size, size))
    with ZipFile(BytesIO(index.read_bytes())) as archive:
        items = [m for m in archive.infolist() if not m.is_dir()]
        def label(m):
            return PurePosixPath(m.filename.replace(chr(92),"/")).parent.name
        print(len(items), Counter(label(m) for m in items), flush=True)
        sheet = Image.new("RGB", (720, 600), "white")
        draw = ImageDraw.Draw(sheet)
        for row, category in enumerate(("stem_fly","aphid","healthy","leaf_blight")):
            candidates = [m for m in items if label(m)==category]
            for col in range(5):
                m = candidates[len(candidates)*col//5]
                path = ROOT / (hashlib.sha256(m.filename.encode()).hexdigest()+".jpg")
                if not path.exists():
                    if m.file_size > 5000000 or m.compress_type not in (0,8):
                        continue
                    data = block(m.header_offset+TOTAL-size, m.compress_size+2048)
                    if data[:4]!=b"PK\x03\x04":
                        raise ValueError("ZIP header mismatch")
                    off = 30 + sum(struct.unpack_from("<HH", data, 26))
                    raw = data[off:off+m.compress_size]
                    if m.compress_type == 8:
                        raw = zlib.decompressobj(-15).decompress(raw, m.file_size+1)
                    if len(raw)!=m.file_size or zlib.crc32(raw)!=m.CRC:
                        raise ValueError("ZIP CRC mismatch")
                    path.write_bytes(raw)
                with Image.open(path) as im:
                    thumb = ImageOps.exif_transpose(im)
                    thumb.thumbnail((140,130))
                    sheet.paste(thumb, (144*col,150*row))
                    draw.text((144*col,150*row+131),category,"black")
            sheet.save(ROOT / "review.jpg",quality=92)


if __name__ == "__main__":
    main()
