"""Additional four-class MobileNet baseline, with a separate damage-only report."""
import json
from pathlib import Path

import torch
import torch.nn.functional as F

from ml.model import network
from ml.pilot import BASE, RUN, features, fit, metrics, reviewed

ARCH = "mobilenet_v3_small"
NAMES = ["chewing", "healthy", "gray_spot", "leaf_blight"]
FOLDERS = ["Fall_Armyworm", "Healthy", "Gray_Spot", "Leaf_Blight"]
# Full-resolution visual review. Holes or missing margins, no conspicuous insect.
DAMAGE_IDS = {433,439,451,457,463,469,475,481,493,499,505,511,517,523}


def targets(rows, part):
    ids = [FOLDERS.index(Path(r["path"]).parent.name) for r in rows if r["split"] == part]
    return torch.tensor(ids * (2 if part == "train" else 1))


def main():
    torch.set_num_threads(2)
    rows = reviewed()
    root = BASE / "four"
    root.mkdir(exist_ok=True)
    fit(rows, ARCH, labels=NAMES, output=root, targets=targets)
    test = [r for r in rows if r["split"] == "test"]
    results = {}
    for path in [root / (ARCH + ".pt"), Path("artifacts/maize.pt")]:
        meta = torch.load(path, map_location="cpu", weights_only=True)
        assert meta["fingerprint"] == RUN
        labels = meta["labels"]
        model = network(meta["arch"], len(labels)).eval()
        model.load_state_dict(meta["state"])
        x, y = features(model, rows, meta["arch"], "test")
        if labels == NAMES:
            y = targets(rows, "test")
        with torch.no_grad():
            score, pred = model.classifier(x).softmax(1).max(1)
        sim = (F.normalize(x) @ meta["centroids"].T).amax(1)
        accepted = (sim >= meta["min_similarity"]) & (score >= meta["threshold"])
        mask = torch.tensor([r["label"]=="chewing" and int(Path(r["path"]).stem.split("_")[-1])
                             in DAMAGE_IDS for r in test])
        assert int(mask.sum()) == len(DAMAGE_IDS)
        result = metrics(y, pred, labels)
        result.update(accepted=int(accepted.sum()), accepted_correct=int(((y==pred) & accepted).sum()),
                      damage_only=dict(total=int(mask.sum()), matched=int((mask & (pred==0)).sum()),
                                       accepted_correct=int((mask & (pred==0) & accepted).sum()),
                                       deferred=int((mask & ~accepted).sum())),
                      false_alerts=int(((y!=0) & (pred==0) & accepted).sum()))
        print(meta["arch"], result)
        results[meta["arch"]] = result
    (root / "evaluation.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
