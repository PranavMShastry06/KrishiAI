"""Evaluate a locked candidate on a reviewed holdout, with CPU runtime inputs."""
from collections import Counter
import json
import torch

from ml.tea_train import APPROVED, OUT, LABELS, digest, panel, network, embed, evaluate

ASSAM = "72f5ad471dcef89b14ccf06af4a94f0803b1864b0fa5419d55a6653f116bd60e"
PAPER = OUT/(APPROVED[:12]+"-paper")
SMALL = "mobilenet_v3_small"


def score(path, data, name, paper=False):
    torch.set_num_threads(2)
    validation = json.loads(path.with_suffix(".json").read_text())
    if digest(path) != validation["checkpoint"] or not validation["passes"]:
        raise ValueError("Unverified candidate")
    meta = torch.load(path, map_location="cpu", weights_only=True)
    model = network(meta["arch"],len(LABELS)).eval()
    model.load_state_dict(meta.pop("state"))
    x,y = embed(model,data,"cpu")
    usable = None
    if paper:
        from PIL import Image, ImageOps
        from ml.tea_photo import plain_backing
        def check(r):
            with Image.open(r["path"]) as im:
                return plain_backing(ImageOps.exif_transpose(im).convert("RGB"))
        usable = torch.tensor([check(r) for r in data])
    report = evaluate(model.classifier,x,y,meta,usable)
    if paper:
        report["outside_backing"] = int((~usable).sum())
    report.update(checkpoint=digest(path),controls=dict(Counter(r["source_label"] for r in data)))
    (path.parent/(name+".json")).write_text(json.dumps(report,indent=2))
    print(name,report["matrix"],report["macro avg"],report["accuracy"],
          report["accepted"],report["correct_accepted"],report["accepted_damage_correct"],
          report["false_alerts"],report["passes"])
    return report


if __name__=="__main__":
    score(PAPER/(SMALL+".pt"), panel(OUT/"assam.csv",ASSAM), "assam")
