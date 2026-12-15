"""Train only a pinned crop panel. Validation selects the checkpoint before testing."""
import argparse
import hashlib
import json
from pathlib import Path

import torch
import torch.nn.functional as F

from ml.pilot import features, fit, metrics, reviewed
from ml.model import network

MAPPING = {
    "rice": {"dead_heart": "Stem borer", "white_head": "Stem borer"},
    "soybean": {"chewing": "Caterpillar or semilooper"},
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("crop", choices=MAPPING)
    parser.add_argument("--deploy", action="store_true")
    parser.add_argument("--fresh", action="store_true", help="Evaluate EfficientNet on the second soybean holdout")
    args = parser.parse_args()
    crop = args.crop
    manifest = Path("ml") / (crop + ".csv")
    if args.fresh:
        if crop != "soybean":
            parser.error("Fresh panel is only for soybean")
        manifest = Path("ml/soybean_fresh.csv")
    rows = reviewed(manifest)
    labels = sorted(set(r["label"] for r in rows))
    mapping = MAPPING[crop]
    if not {"healthy","non_insect"} < set(labels) or not set(labels) <= set(mapping) | {"healthy","non_insect"}:
        raise ValueError("Missing controls or unreviewed label")
    for part in ("train","val","test"):
        for label in labels:
            if sum(r["split"]==part and r["label"]==label for r in rows) < 3:
                raise ValueError(f"Insufficient {part} {label} examples")
    run = hashlib.sha256(manifest.read_bytes().replace(b"\r\n",b"\n")).hexdigest()[:12]
    root = Path("artifacts") / f"{crop}-{run}"
    root.mkdir(exist_ok=True)
    torch.set_num_threads(2)
    arch = "efficientnet_b0" if args.fresh else "mobilenet_v3_small"
    weight = root / (arch + ".pt")
    if not args.deploy:
        val = fit(rows, arch, labels=labels, output=root, crop=crop, mapping=mapping, run=run)
        if val["macro avg"]["f1-score"] < .70:
            print("Validation insufficient. No deployment.")
            return
        meta = torch.load(weight, weights_only=True)
        model = network(arch, len(labels)).eval()
        model.load_state_dict(meta["state"])
        with torch.no_grad():
            x,y = features(model, rows, arch, "test", root, labels)
            score, pred = model.classifier(x).softmax(1).max(1)
        sim = (F.normalize(x) @ meta["centroids"].T).amax(1)
        accepted = (sim >= meta["min_similarity"]) & (score >= meta["threshold"])
        insect = torch.tensor([label in mapping for label in labels])
        damage = insect[y]
        report = metrics(y, pred, labels)
        report.update(accepted=int(accepted.sum()), correct_accepted=int((accepted & (y==pred)).sum()),
                      damage_only=int(damage.sum()), accepted_damage_correct=int((damage & accepted & (y==pred)).sum()),
                      false_alerts=int((~damage & insect[pred] & accepted).sum()),
                      checkpoint=hashlib.sha256(weight.read_bytes()).hexdigest())
        (root / "test.json").write_text(json.dumps(report, indent=2))
        print(root, report)
        return
    report = json.loads((root / "test.json").read_text())
    if (report["checkpoint"] != hashlib.sha256(weight.read_bytes()).hexdigest() or
            report["macro avg"]["f1-score"] < .70 or report["false_alerts"] or
            report["accepted_damage_correct"] < report["damage_only"]*.5 or
            report["correct_accepted"] < report["accepted"]*.85):
        raise ValueError("Insufficient evidence for an experimental deployment")
    destination = Path("artifacts") / (crop + ".pt")
    if destination.exists():
        raise FileExistsError("Preserve existing deployment")
    temp = destination.with_suffix(".tmp")
    temp.write_bytes(weight.read_bytes())
    temp.rename(destination)


if __name__ == "__main__":
    main()
