"""Train only a pinned crop panel. Validation selects the checkpoint before testing."""
import argparse
import hashlib
import json
from pathlib import Path

import torch
import torch.nn.functional as F

from ml.pilot import features, fit, metrics, reviewed, save
from ml.model import network

MAPPING = {
    "rice": {"dead_heart": "Stem borer", "white_head": "Stem borer"},
    "soybean": {"chewing": "Caterpillar or semilooper"},
}

APPROVED = {
    "rice.csv": "9b2bb3273ed94aca9a3fd593f5476047006505118abec69753008aab22d2f16d",
    "soybean.csv": "26b925dc766d758717230d0b4eb91759a9dc4cfc0e8e002a0153ce7cae228904",
    "soybean_fresh.csv": "eb38ffc51483607382e3bf24971d23427d15244bcd4418f5195c1ff6b068ba3c",
}


def approved_run(manifest):
    digest = hashlib.sha256(manifest.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != APPROVED.get(manifest.name):
        raise ValueError("Manifest review required")
    return digest[:12]


@torch.no_grad()
def calibrate(head, x, y):
    """Bound sharpening on small, perfectly separated validation panels."""
    logits = head(x)
    temperatures = (1., .5, .75, 1.25, 1.5, 1.75, 2.)
    losses = {t: F.cross_entropy(logits / t, y).item() for t in temperatures}
    t = min(losses, key=losses.get)
    head[-1].weight.div_(t)
    head[-1].bias.div_(t)
    return dict(temperature=t, validation_nll_before=losses[1.], validation_nll=losses[t])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("crop", choices=MAPPING)
    parser.add_argument("--deploy", action="store_true")
    parser.add_argument("--fresh", action="store_true", help="Evaluate EfficientNet on the second soybean holdout")
    parser.add_argument("--calibrate", action="store_true", help="Rescale a completed --fresh checkpoint")
    args = parser.parse_args()
    if args.calibrate and not args.fresh:
        parser.error("Calibration requires --fresh")
    crop = args.crop
    manifest = Path("ml") / (crop + ".csv")
    if args.fresh:
        if crop != "soybean":
            parser.error("Fresh panel is only for soybean")
        manifest = Path("ml/soybean_fresh.csv")
    run = approved_run(manifest)
    rows = reviewed(manifest)
    labels = sorted(set(r["label"] for r in rows))
    mapping = MAPPING[crop]
    if not {"healthy","non_insect"} < set(labels) or not set(labels) <= set(mapping) | {"healthy","non_insect"}:
        raise ValueError("Missing controls or unreviewed label")
    for part in ("train","val","test"):
        for label in labels:
            if sum(r["split"]==part and r["label"]==label for r in rows) < 3:
                raise ValueError(f"Insufficient {part} {label} examples")
    root = Path("artifacts") / f"{crop}-{run}"
    root.mkdir(exist_ok=True)
    torch.set_num_threads(2)
    arch = "efficientnet_b0" if args.fresh else "mobilenet_v3_small"
    source = root / (arch + ".pt")
    weight = root / "calibrated.pt" if args.calibrate else source
    result = root / ("calibrated.json" if args.calibrate else "test.json")
    if not args.deploy:
        if args.calibrate:
            val = json.loads(source.with_suffix(".json").read_text())
            baseline = json.loads((root / "test.json").read_text())
            if hashlib.sha256(source.read_bytes()).hexdigest() != baseline["checkpoint"]:
                raise ValueError("Stale baseline")
        else:
            val = fit(rows, arch, labels=labels, output=root, crop=crop, mapping=mapping, run=run)
        if val["macro avg"]["f1-score"] < .70:
            print("Validation insufficient. No deployment.")
            return
        meta = torch.load(source, weights_only=True)
        model = network(arch, len(labels)).eval()
        model.load_state_dict(meta["state"])
        calibration = {}
        if args.calibrate:
            v, truth = features(model, rows, arch, "val", root, labels)
            calibration = calibrate(model.classifier, v, truth)
            meta.update(state=model.state_dict(), calibration=calibration,
                        fingerprint=run + "-temperature-v1")
            save(weight, meta)
        with torch.no_grad():
            x,y = features(model, rows, arch, "test", root, labels)
            logits = model.classifier(x)
            score, pred = logits.softmax(1).max(1)
        sim = (F.normalize(x) @ meta["centroids"].T).amax(1)
        accepted = (sim >= meta["min_similarity"]) & (score >= meta["threshold"])
        insect = torch.tensor([label in mapping for label in labels])
        damage = insect[y]
        report = metrics(y, pred, labels)
        report.update(accepted=int(accepted.sum()), correct_accepted=int((accepted & (y==pred)).sum()),
                      damage_only=int(damage.sum()), accepted_damage_correct=int((damage & accepted & (y==pred)).sum()),
                      false_alerts=int((~damage & insect[pred] & accepted).sum()),
                      checkpoint=hashlib.sha256(weight.read_bytes()).hexdigest())
        if args.calibrate:
            report.update(calibration=calibration, test_nll=F.cross_entropy(logits, y).item(),
                          test_nll_before=F.cross_entropy(logits * calibration["temperature"], y).item())
        result.write_text(json.dumps(report, indent=2))
        print(root, report)
        return
    report = json.loads(result.read_text())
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
