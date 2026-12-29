"""Natural backgrounds are an independent stress test, never training data."""
import random
from ml.tea_audit import OUT, rows, pairs
from ml.tea_review import LABELS, manifest, sheets


def field():
    photos = rows("C")
    if len(photos)!=2500:
        raise ValueError("Incomplete field data")
    valid = [r for r in photos if "error" not in r]
    paper = rows("A") + rows("B")
    import numpy as np
    flagged = {s for a,b,*_ in pairs(valid) for s in (a,b)}
    # Avoid comparing all paper pairs a second time when reproducing this check.
    for key,threshold in [("phash",5),("dhash",4)]:
        hashes = np.array([r[key] for r in paper if "error" not in r],dtype=np.uint64)
        for r in valid:
            if np.any(np.bitwise_count(hashes ^ np.uint64(r[key]))<=threshold):
                flagged.add(r["id"])
    print("C quarantined",len(flagged))
    random.Random(20261230).shuffle(valid)
    selected = []
    for label,index,size in [("Helopeltis",0,45),("Healthy_Leaf",1,35),
                             ("Blight",2,20),("Red_Rust",2,20)]:
        selected.extend([dict(r,group="C",target=LABELS[index],split="external")
                         for r in valid if r["label"]==label and r["id"] not in flagged][:size])
    return selected


DROP = {4,6,11,14,16,21,22,23,30,33,36,37,41,42,43,46,47,54,55,61,65,66,71,73,75,
        84,87,92,93,96,99,100,102,112,113,115,117,118,119}


if __name__=="__main__":
    data = field()
    sheets(data,"field",86)
    manifest(data,DROP,OUT/"field.csv")

FIELD = "6e7881ca0eb5e1e95729c0e1f3d8d894d4364158e9b53d6bd40c32d1cbb0abb8"


def stress():
    from ml.tea_release import WEIGHT, score, panel
    return score(WEIGHT,panel(OUT/"field.csv",FIELD),"field",True)


def diagnostic():
    """Report transfer through the model gates alone. Never changes app settings."""
    from ml.tea_release import WEIGHT, score, panel
    return score(WEIGHT,panel(OUT/"field.csv",FIELD),"field_model_only")


def differential():
    """Unseen mirid injury may resemble the target. Never relabel it healthy."""
    import json
    flags = {s for line in (OUT/"A-pairs.jsonl").read_text().splitlines()
             for s in json.loads(line)[:2]}
    pool = [dict(r,split="challenge") for r in rows("A")
            if r["label"]=="Green mirid bug" and r["id"] not in flags]
    random.Random(20261230).shuffle(pool)
    return pool[:40]


def replay():
    """Simulate the gallery picker on two out-of-scope cohorts through both runtimes."""
    import json
    from collections import Counter
    import numpy as np
    import onnxruntime as ort
    import requests
    from io import BytesIO
    from pathlib import Path
    from ml.export_mobile import runtime_options, decision
    from ml.model import image_tensor
    from ml.tea_photo import plain_backing
    from ml.tea_train import panel
    from ml.verify_api import instance
    from PIL import Image, ImageOps

    mirids = [r for i,r in enumerate(differential())
              if i not in {0,3,4,11,12,14,18,22,26,31,39}]
    session = ort.InferenceSession("artifacts/mobile/tea.onnx",runtime_options("tea"),
                                   providers=["CPUExecutionProvider"])
    meta = json.loads(Path("artifacts/mobile/tea.json").read_text())
    output = {}
    with instance() as url, requests.Session() as client:
        for name, batch in [("field",panel(OUT/"field.csv",FIELD)),("mirid",mirids)]:
            local,server = Counter(),Counter()
            for r in batch:
                with Image.open(r["path"]) as photo:
                    photo.draft("RGB",(1600,1600))
                    image = ImageOps.exif_transpose(photo).convert("RGB")
                    image.thumbnail((1600,1600))
                    buf = BytesIO()
                    image.save(buf,"JPEG",quality=92)
                rgb = Image.open(BytesIO(buf.getvalue())).convert("RGB")
                label = "uncertain"
                if plain_backing(rgb):
                    scores = session.run(None,{"image":image_tensor(rgb)[None].numpy()})
                    best,similar,confident = decision(scores,meta)
                    if similar and confident:
                        label = meta["labels"][best]
                local[label] += 1
                reply = client.post(url+"/scan/",files={"image":buf.getvalue()},
                                    data={"crop":"tea"},timeout=60)
                reply.raise_for_status()
                result = reply.json()
                server[result["damage_type"] or result["status"]] += 1
            output[name] = dict(onnx=local,http=server)
    print(output)
    (OUT/"challenge.json").write_text(json.dumps(output,indent=2))
