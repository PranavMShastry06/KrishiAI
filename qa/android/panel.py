"""Prepare private, numbered inputs and CPU references for a connected Field replay."""
import csv
import json
from pathlib import Path
from shutil import copyfile

import onnxruntime as ort
from PIL import Image, ImageOps

from ml.export_mobile import decision, runtime_options
from ml.model import image_tensor
from ml.pilot import crop_panel
from ml.tea_photo import plain_backing

ROOT = Path("artifacts/hardware")
PACK = ROOT / "fixtures"


def prepare():
    PACK.mkdir(parents=True, exist_ok=False)
    with open("artifacts/demo7-samples/index.csv", encoding="utf-8-sig") as index:
        samples = list(csv.DictReader(index))
    references = []
    for crop in ("maize", "rice", "soybean", "tea"):
        assets = Path("artifacts/mobile")
        meta = json.loads((assets / f"{crop}.json").read_text())
        session = ort.InferenceSession(str(assets / f"{crop}.onnx"), runtime_options(crop),
                                       providers=["CPUExecutionProvider"])
        cases = [("panel", Path(row["path"]), row["label"]) for row in crop_panel(crop)
                 if row["split"] == "test"]
        cases.extend(("gallery", Path("artifacts/demo7-samples/images") / row["file"],
                      row["expected"]) for row in samples if row["crop"] == crop)
        for source, path, label in cases:
            dest = PACK / f"{len(references)}.jpg"
            # Match ml.offline_panel.picker and retain the exact bytes for both decoders.
            with Image.open(path) as image:
                if max(image.size) <= 1600:
                    copyfile(path, dest)
                else:
                    image.draft("RGB", (1600, 1600))
                    photo = ImageOps.exif_transpose(image).convert("RGB")
                    photo.thumbnail((1600, 1600))
                    photo.save(dest, "JPEG", quality=92)
            with Image.open(dest) as encoded:
                photo = ImageOps.exif_transpose(encoded).convert("RGB")
            output = session.run(None, {"image": image_tensor(photo)[None].numpy()})
            index, similar, confident = decision(output, meta)
            accepted = similar and confident and (crop != "tea" or plain_backing(photo))
            references.append(dict(crop=crop, source=source, label=label,
                                   model=meta["fingerprint"], score=float(output[0].max()),
                                   decision=meta["labels"][index] if accepted else "uncertain"))
        print(crop, len(cases), flush=True)
    (ROOT / "references.json").write_text(json.dumps(references))
    (PACK / "crops.txt").write_text("".join(row["crop"] + "\n" for row in references))
    Image.new("RGB", (120, 90), "white").save(PACK / "blank.jpg")
    exif = Image.Exif()
    exif[274] = 6
    Image.new("RGB", (3000, 1000), "black").save(PACK / "rotate.jpg", exif=exif)
    (PACK / "bad.jpg").write_bytes(b"invalid")
    for locale in ("en", "hi", "kn", "ml", "ta", "te"):
        strings = json.loads(Path(f"mobile/lib/l10n/app_{locale}.arb").read_text())
        text = "\n".join(v for v in strings.values() if isinstance(v, str) and "{" not in v)
        (PACK / f"{locale}.txt").write_text(text, encoding="utf8")


if __name__ == "__main__":
    prepare()
