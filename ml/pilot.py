"""CPU transfer learning on the pinned, screened maize pilot."""
import csv
import hashlib
import json
import statistics
import time
from pathlib import Path

import torch
import torch.nn.functional as F
from sklearn.metrics import classification_report, confusion_matrix

from ml.model import network, tensor

MANIFEST = Path("ml/maize.csv")
OUT = Path("artifacts")
LABELS = ["chewing", "healthy", "non_insect"]
MAPPING = dict(chewing="Fall armyworm", healthy="", non_insect="")
RUN = hashlib.sha256(MANIFEST.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:12]
BASE = OUT / ("pilot-" + RUN)
BASE.mkdir(parents=True, exist_ok=True)


def save(path, data):
    temp = path.with_suffix(".tmp")
    torch.save(data, temp)
    temp.replace(path)


def crop_panel(crop):
    """Return the reviewed records used by the private regression runners."""
    if crop == "tea":
        from ml.tea_mixed import PANEL
        from ml.tea_train import panel
        return panel(OUT / "tea/panel.csv", PANEL)
    name = "soybean_fresh" if crop == "soybean" else crop
    return reviewed(Path("ml") / (name + ".csv"))


def reviewed(manifest=MANIFEST):
    with manifest.open() as f:
        rows = list(csv.DictReader(f))
    seen, groups = set(), {}
    for r in rows:
        sha = hashlib.sha256(Path(r["path"]).read_bytes()).hexdigest()
        if sha != r["sha256"] or sha in seen or groups.setdefault(r["group"], r["split"]) != r["split"]:
            raise ValueError(r["path"])
        seen.add(sha)
    return rows


@torch.no_grad()
def features(model, rows, arch, part, cache=BASE, classes=LABELS):
    path = cache / f"{arch}-{part}.pt"
    if path.exists():
        return torch.load(path, weights_only=True)
    data = [r for r in rows if r["split"] == part]
    x, y = [], []
    for augment in ([False, True] if part == "train" else [False]):
        torch.manual_seed(91)
        for start in range(0, len(data), 4):
            batch = data[start:start+4]
            images = torch.stack([tensor(r["path"], augment) for r in batch])
            x.append(model.avgpool(model.features(images)).flatten(1))
            y.extend(classes.index(r["label"]) for r in batch)
    result = torch.cat(x), torch.tensor(y)
    save(path, result)
    return result


def metrics(y, pred, labels=LABELS):
    report = classification_report(y.tolist(), pred.tolist(), labels=list(range(len(labels))),
                                   target_names=labels, output_dict=True, zero_division=0)
    report["matrix"] = confusion_matrix(y, pred, labels=list(range(len(labels)))).tolist()
    report["order"] = labels
    return report


@torch.no_grad()
def latency(model, path):
    x = tensor(path).unsqueeze(0)
    model(x)
    samples = []
    for _ in range(12):
        start = time.perf_counter()
        model(x)
        samples.append((time.perf_counter()-start)*1000)
    return round(statistics.median(samples), 2)


def fit(rows, arch, labels=LABELS, output=BASE, targets=None, crop="maize", mapping=MAPPING, run=RUN):
    torch.manual_seed(42)
    model = network(arch, len(labels), True).eval()
    cache, classes = (BASE, LABELS) if targets else (output, labels)
    x, y = features(model, rows, arch, "train", cache, classes)
    v, truth = features(model, rows, arch, "val", cache, classes)
    if targets is not None:
        y = targets(rows, 'train')
        truth = targets(rows, 'val')
    head = model.classifier
    opt = torch.optim.AdamW(head.parameters(), lr=.001)
    resume = output / f"{arch}-resume.pt"
    best = output / f"{arch}-best.pt"
    state = dict(epoch=0, score=-1, stale=0)
    if resume.exists():
        state = torch.load(resume, weights_only=True)
        head.load_state_dict(state["head"])
        opt.load_state_dict(state["optimizer"])
    while state["epoch"] < 35 and state["stale"] < 6:
        torch.manual_seed(100 + state["epoch"])
        head.train()
        for ids in torch.randperm(len(y)).split(16):
            opt.zero_grad()
            loss = F.cross_entropy(head(x[ids]), y[ids], weight=1/y.bincount().float())
            loss.backward()
            opt.step()
        head.eval()
        with torch.no_grad():
            report = metrics(truth, head(v).argmax(1), labels)
        score = report["macro avg"]["f1-score"]
        state["epoch"] += 1
        state["stale"] += 1
        if score > state["score"]:
            save(best, head.state_dict())
            state.update(score=score, stale=0, best_epoch=state["epoch"])
        state.update(head=head.state_dict(), optimizer=opt.state_dict())
        save(resume, state)
    head.load_state_dict(torch.load(best, weights_only=True))
    model.eval()
    centers = F.normalize(torch.stack([F.normalize(x[y == i]).mean(0) for i in range(len(labels))]))
    sim = (F.normalize(v) @ centers.T).amax(1)
    cutoff = float(torch.quantile(sim, .05))
    with torch.no_grad():
        report = metrics(truth, head(v).argmax(1), labels)
    path = output / f"{arch}.pt"
    save(path, dict(state=model.state_dict(), labels=labels, mapping={k: mapping.get(k, "") for k in labels}, arch=arch,
                    crop=crop, threshold=.70, min_similarity=cutoff, centroids=centers,
                    experimental=True, fingerprint=run))
    report.update(epoch=state["best_epoch"], epochs_run=state["epoch"], bytes=path.stat().st_size,
                  median_ms=latency(model, next(r["path"] for r in rows if r["split"]=="val")),
                  min_similarity=cutoff)
    path.with_suffix(".json").write_text(json.dumps(report, indent=2))
    print(arch, report, flush=True)
    return report


def main():
    torch.set_num_threads(2)
    rows = reviewed()
    reports = {name: fit(rows, name) for name in ("mobilenet_v3_small", "efficientnet_b0")}
    best = max(r["macro avg"]["f1-score"] for r in reports.values())
    contenders = [a for a,r in reports.items() if r["macro avg"]["f1-score"] >= best-.02]
    winner = min(contenders, key=lambda a: (reports[a]["median_ms"], reports[a]["bytes"]))
    (BASE / "selection.txt").write_text(winner)
    print(BASE, winner)


if __name__ == "__main__":
    main()
