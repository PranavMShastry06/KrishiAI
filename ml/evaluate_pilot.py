"""One held-out evaluation after architecture selection. Never fit on these results."""
import json
from pathlib import Path

import torch
from torch.nn import functional as F

from ml.pilot import BASE, LABELS, RUN, features, metrics, network, reviewed


@torch.no_grad()
def main():
    torch.set_num_threads(2)
    rows = reviewed()
    arch = (BASE / "selection.txt").read_text()
    path = BASE / f"{arch}.pt"
    saved = torch.load(path, weights_only=True)
    assert saved["fingerprint"] == RUN
    model = network(arch, len(LABELS))
    model.load_state_dict(saved["state"])
    model.eval()
    x, y = features(model, rows, arch, "test")
    scores, pred = model.classifier(x).softmax(1).max(1)
    sim = (F.normalize(x) @ saved["centroids"].T).amax(1)
    accepted = (sim >= saved["min_similarity"]) & (scores >= saved["threshold"])
    report = metrics(y, pred)
    report.update(architecture=arch, accepted=int(accepted.sum()),
                  accepted_correct=int(((pred == y) & accepted).sum()),
                  chewing_accepted_correct=int(((y == 0) & (pred == 0) & accepted).sum()),
                  false_insect_alerts=int(((y != 0) & (pred == 0) & accepted).sum()))
    print(report)
    (BASE / "test.json").write_text(json.dumps(report, indent=2))
    if report["macro avg"]["f1-score"] < .70 or not report["chewing_accepted_correct"]:
        raise RuntimeError("Insufficient evidence for even a local demo")
    dest = Path("artifacts/maize.pt")
    if dest.exists() and dest.read_bytes() != path.read_bytes():
        raise FileExistsError("Preserve existing deployment")
    if not dest.exists():
        temp = dest.with_suffix(".tmp")
        temp.write_bytes(path.read_bytes())
        temp.rename(dest)


if __name__ == "__main__":
    main()
