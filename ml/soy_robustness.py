"""Sensitivity analysis on validation images only. Never updates calibration or weights."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageEnhance, ImageOps


def validation_rows():
    """Verify grouping and uniqueness across the manifest before opening validation files."""
    groups = {}
    seen = set()
    with Path("ml/soybean_fresh.csv").open(encoding="utf8") as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        if not row["group"] or groups.setdefault(row["group"], row["split"]) != row["split"]:
            raise ValueError("Split leakage")
        if row["sha256"] in seen:
            raise ValueError("Duplicate record")
        seen.add(row["sha256"])
    return [row for row in rows if row["split"] == "val"]


def normalized(image):
    """Replicate the frozen classifier's 224-square RGB input without importing PyTorch."""
    rgb = np.asarray(image.resize((224,224),Image.Resampling.BILINEAR),np.float32)/255
    mean = np.array([.485,.456,.406],np.float32)
    std = np.array([.229,.224,.225],np.float32)
    return np.ascontiguousarray(((rgb-mean)/std).transpose(2,0,1)[None])


def evaluate():
    """Apply one variation at a time and count changes relative to the same leaf."""
    root = Path("artifacts/mobile")
    approved = json.loads(Path("docs/metrics/mobile-assets.json").read_text())
    for name in ("soybean.json","soybean.onnx"):
        with (root/name).open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=approved[name]:
                raise ValueError("Unreviewed model asset")
    meta = json.loads((root/"soybean.json").read_text())
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    session = ort.InferenceSession(str(root/"soybean.onnx"),options,providers=["CPUExecutionProvider"])
    rows = validation_rows()
    if len(rows)!=14:
        raise ValueError("Panel changed")
    variants = {
        "original": lambda im: im,
        "brightness_075": lambda im: ImageEnhance.Brightness(im).enhance(.75),
        "brightness_125": lambda im: ImageEnhance.Brightness(im).enhance(1.25),
        "contrast_075": lambda im: ImageEnhance.Contrast(im).enhance(.75),
        "mirror": ImageOps.mirror,
    }
    results = {name:Counter(accepted=0,correct=0,alerts=0,false_alerts=0,changed=0) for name in variants}
    for row in rows:
        path = Path(row["path"])
        if hashlib.sha256(path.read_bytes()).hexdigest()!=row["sha256"]:
            raise ValueError("Changed image")
        with Image.open(path) as source:
            image = ImageOps.exif_transpose(source).convert("RGB")
        for name, transform in variants.items():
            prob,sim = session.run(None,{"image":normalized(transform(image))})
            if not np.isfinite(prob).all() or not np.isfinite(sim).all():
                raise ValueError("Nonfinite model output")
            label = "uncertain"
            if sim.item()>=meta["min_similarity"] and prob.max()>=meta["threshold"]:
                label = meta["labels"][int(prob.argmax())]
            if name=="original":
                baseline=label
            result = results[name]
            result["changed"] += int(label!=baseline)
            result["accepted"] += int(label!="uncertain")
            result["correct"] += int(label==row["label"])
            result["alerts"] += int(label=="chewing")
            result["false_alerts"] += int(label=="chewing" and row["label"]!="chewing")
    return dict(split="val",checkpoint=meta["fingerprint"],
                support=Counter(row["label"] for row in rows),results=results)


if __name__=="__main__":
    report=json.dumps(evaluate(),indent=2)
    Path("artifacts/soy-robustness.json").write_text(report+"\n")
    print(report)
