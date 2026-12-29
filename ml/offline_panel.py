"""Evaluate the local ONNX graphs on the frozen panels, before server JPEG re-encoding."""
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
from statistics import median
from time import perf_counter

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps
import torch

from backend.app.services.registry import load_crop, MODELS
from ml.export_mobile import runtime_options, Classifier, decision
from ml.model import image_tensor
from ml.pilot import crop_panel


def picker(path):
    """Approximate picker limits while keeping the phone codec outside this CPU experiment."""
    with Image.open(path) as original:
        if max(original.size) <= 1600:
            return ImageOps.exif_transpose(original).convert("RGB")
        original.draft("RGB", (1600,1600))
        image = ImageOps.exif_transpose(original).convert("RGB")
        image.thumbnail((1600,1600))
        data = BytesIO()
        image.save(data,"JPEG",quality=92)
        with Image.open(data) as jpeg:
            return jpeg.convert("RGB")


@torch.no_grad()
def evaluate(crop):
    root = Path("artifacts/mobile")
    rows = [row for row in crop_panel(crop) if row["split"]=="test"]
    meta = json.loads((root/(crop+".json")).read_text())
    if not load_crop(crop):
        raise ValueError(crop)
    model, original = MODELS.pop(crop)
    for key in ("fingerprint","threshold","min_similarity","mapping","labels"):
        source = list(original[key]) if key == "labels" else original[key]
        if source != meta[key]:
            raise ValueError(key)
    reference = Classifier(model,original["centroids"]).eval()
    options = runtime_options(crop)
    session = ort.InferenceSession(str(root/(crop+".onnx")),options,providers=["CPUExecutionProvider"])
    labels = meta["labels"]
    matrix = np.zeros((len(labels),len(labels)+1),dtype=int)
    times, errors, rejected = [], [], Counter()
    for row in rows:
        photo = picker(row["path"])
        image = image_tensor(photo)[None]
        expected = [v.numpy() for v in reference(image)]
        start = perf_counter()
        actual = session.run(None,{"image":image.numpy()})
        times.append((perf_counter()-start)*1000)
        for a,b in zip(actual,expected,strict=True):
            errors.append(float(np.abs(a-b).max()))
            np.testing.assert_allclose(a,b,rtol=0,atol=2e-5,equal_nan=False)
        if decision(actual,meta) != decision(expected,meta):
            raise ValueError("Decision mismatch")
        index,similar,confident = decision(actual,meta)
        from ml.tea_photo import plain_backing
        if crop == "tea" and not plain_backing(photo):
            rejected["backing"] += 1
            index = len(labels)
        elif not similar or not confident:
            rejected[row["label"]+("_score" if similar else "_similarity")]+=1
            index=len(labels)
        matrix[labels.index(row["label"]),index]+=1
    tp=matrix.diagonal()
    support=matrix.sum(axis=1)
    predicted=matrix[:,:-1].sum(axis=0)
    controls=[labels.index(key) for key in ("healthy","non_insect")]
    pests=[i for i in range(len(labels)) if i not in controls]
    return dict(version=meta["fingerprint"],labels=labels,columns=labels+["uncertain"],
                matrix=matrix.tolist(),rejections=dict(rejected),tested=len(rows),
                completed=int(predicted.sum()),correct=int(tp.sum()),
                damage_hits=int(tp[pests].sum()),damage_total=int(support[pests].sum()),
                false_alerts=int(matrix[np.ix_(controls,pests)].sum()),
                controls=int(support[controls].sum()),
                precision=(tp/np.maximum(predicted,1)).tolist(),recall=(tp/support).tolist(),
                macro_f1=float(np.mean(2*tp/(support+predicted))),
                median_ort_ms=round(median(times),2),max_abs_error=max(errors),
                bytes=(root/(crop+".onnx")).stat().st_size)


if __name__=="__main__":
    results={}
    for crop in ("rice","maize","soybean","tea"):
        results[crop]=evaluate(crop)
        print(crop,results[crop],flush=True)
    Path("artifacts/offline-panel.json").write_text(json.dumps(results,indent=2)+"\n")
