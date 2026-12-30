"""Freeze visual exclusions before loading either model on independent sources."""
import json
from collections import Counter
from ml.soy_external import OUT
from ml.tea_review import OUT as SHEETS, manifest

# Sheet indices. Retain visible tissue loss without an obvious insect subject,
# close healthy foliage and clear disease controls without mixed hole patterns.
KEEP = {
    1,2,14,21,24,25,29,30,35,39,42,43,44,46,56,57,59,74,83,94,95,98,
    101,102,103,104,105,106,107,108,109,110,111,112,115,116,117,118,119,
    121,123,124,126,127,128,131,
    135,136,141,142,144,146,147,148,150,151,152,153,155,156,158,159,160,161,163,
    164,172,177,198
}


def prepare():
    rows = json.loads((SHEETS/"soy-external-review.json").read_text())
    if len(rows)!=200:
        raise ValueError("Review new sheets")
    manifest(rows,set(range(len(rows)))-KEEP,OUT/"challenge.csv")


if __name__=="__main__":
    prepare()

APPROVED = "bc960f1f01accabad4d06b226c6f0f3582ddcc0560a47c9d2b11ef7ebbd738fb"


def challenge():
    import torch
    import torch.nn.functional as F
    from ml.pilot import reviewed
    from ml.soy_candidate import compare, CANDIDATE, digest, original, improves
    path = OUT/"challenge.csv"
    if digest(path)!=APPROVED:
        raise ValueError("Changed external panel")
    rows = reviewed(path)
    if len({r["group"] for r in rows})!=len(rows):
        raise ValueError("Duplicate group")
    panel = [r for r in rows if r["label"]!="differential"]
    results = compare(panel,"external")
    model,meta = original()
    other = [r for r in rows if r["label"]=="differential"]
    # Beetle injury is neither healthy nor a confirmed target. Count suggestions only.
    from ml.model import tensor
    with torch.no_grad():
        images = torch.stack([tensor(r["path"]) for r in other])
        x = model.avgpool(model.features(images)).flatten(1)
        similar = (F.normalize(x) @ meta["centroids"].T).amax(1)>=meta["min_similarity"]
        for key in ("baseline","candidate"):
            if key=="candidate":
                model.load_state_dict(torch.load(CANDIDATE,weights_only=True)["state"])
            s,p = model.classifier(x).softmax(1).max(1)
            results[key]["beetle"] = dict(tested=len(other),target_suggestions=int(
                ((p==0)&similar&(s>=meta["threshold"])).sum()))
    results["support"] = Counter(r["source_label"] for r in panel)
    results["passes_both"] = improves(results) and improves(json.loads((OUT/"regression.json").read_text()))
    (OUT/"external.json").write_text(json.dumps(results,indent=2))
    print(results["support"],[results[k]["beetle"] for k in ("baseline","candidate")])


def transport():
    """Compare identical gallery tensors and separately replay the API JPEG path."""
    from io import BytesIO
    from pathlib import Path
    import requests
    import numpy as np
    import onnxruntime as ort
    import torch
    from PIL import Image, ImageOps
    from ml.soy_candidate import original, digest
    from ml.pilot import reviewed
    from ml.export_mobile import Classifier, decision, runtime_options
    from ml.model import image_tensor
    from ml.verify_api import instance
    if digest(OUT/"challenge.csv")!=APPROVED:
        raise ValueError("Recheck review")
    model,meta=original()
    graph=Classifier(model,meta["centroids"]).eval()
    session=ort.InferenceSession("artifacts/mobile/soybean.onnx",runtime_options("soybean"),
                                 providers=["CPUExecutionProvider"])
    stats = {"desktop_onnx":Counter(),"http":Counter()}
    with instance() as url, requests.Session() as client, torch.no_grad():
        for r in reviewed(OUT/"challenge.csv"):
            if r["label"]=="differential":
                continue
            with Image.open(r["path"]) as source:
                source.draft("RGB",(1600,1600))
                image=ImageOps.exif_transpose(source).convert("RGB")
                image.thumbnail((1600,1600))
                buf=BytesIO()
                image.save(buf,"JPEG",quality=92)
            x=image_tensor(Image.open(BytesIO(buf.getvalue())).convert("RGB"))[None]
            actual=session.run(None,{"image":x.numpy()})
            expected=[t.numpy() for t in graph(x)]
            for a,b in zip(actual,expected,strict=True):
                np.testing.assert_allclose(a,b,atol=2e-5,rtol=0,equal_nan=False)
            if decision(actual,meta)!=decision(expected,meta):
                raise ValueError("Graph mismatch")
            index,similar,confident=decision(actual,meta)
            label=meta["labels"][index] if similar and confident else None
            response=client.post(url+"/scan/",files={"image":buf.getvalue()},
                                 data={"crop":"soybean"},timeout=60)
            response.raise_for_status()
            for route,pred in [("desktop_onnx",label),("http",response.json()["damage_type"])]:
                counts=stats[route]
                counts["tested"]+=1
                counts["accepted"]+=int(pred is not None)
                counts["correct"]+=int(pred==r["label"])
                counts["true_alerts"]+=int(pred==r["label"]=="chewing")
                counts["false_alerts"]+=int(pred=="chewing" and r["label"]!="chewing")
    print(stats)
    (OUT/"transport.json").write_text(json.dumps(stats,indent=2))
