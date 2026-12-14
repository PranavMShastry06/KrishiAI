import argparse
import hashlib
import json
import random

import numpy as np
import torch
from sklearn.metrics import classification_report, confusion_matrix
from torch.utils.data import DataLoader, WeightedRandomSampler

from ml.audit import OUT, prepare
from ml.model import MODELS, network, tensor


class Photos:
    def __init__(self, rows, labels, part):
        self.rows = [r for r in rows if r["split"] == part]
        self.targets = [labels.index(r["label"]) for r in self.rows]
        self.train = part == "train"

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        return tensor(self.rows[i]["path"], self.train), self.targets[i]


@torch.no_grad()
def evaluate(model, data, labels, device):
    model.eval()
    pred = []
    for x, _ in DataLoader(data, batch_size=8):
        pred.extend(model(x.to(device)).argmax(1).tolist())
    report = classification_report(data.targets, pred, target_names=labels,
                                   output_dict=True, zero_division=0)
    report["matrix"] = confusion_matrix(data.targets, pred).tolist()
    report["order"] = labels
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("crop", choices=["rice","maize","wheat","soybean"])
    parser.add_argument("--arch", choices=MODELS, default="efficientnet_b0")
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    rows = [r for r in prepare() if r["crop"] == args.crop]
    if not rows:
        parser.error("No approved originals for this crop")
    fingerprint = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
    random.seed(42)
    torch.manual_seed(42)
    np.random.seed(42)
    torch.use_deterministic_algorithms(True)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    mapping = {r["label"]:r["pest"] for r in rows}
    labels = sorted(mapping)
    path = OUT / f"{args.crop}-{args.arch}.pt"
    model = network(args.arch, len(labels), not args.test).to(device)
    if args.test:
        saved = torch.load(path, map_location=device, weights_only=True)
        if saved["fingerprint"] != fingerprint:
            raise ValueError("Review changed since training")
        model.load_state_dict(saved["state"])
        metrics = evaluate(model, Photos(rows, labels, "test"), labels, device)
        path.with_suffix(".test.json").write_text(json.dumps(metrics, indent=2))
        return
    train = Photos(rows, labels, "train")
    val = Photos(rows, labels, "val")
    counts = np.bincount(train.targets)
    sampler = WeightedRandomSampler(1.0/counts[train.targets], len(train))
    optimizer = torch.optim.AdamW(model.classifier.parameters(), lr=.001)
    best = -1
    for epoch in range(args.epochs):
        model.train()
        model.features.eval()
        for x, y in DataLoader(train, sampler=sampler, batch_size=8):
            optimizer.zero_grad()
            loss = torch.nn.functional.cross_entropy(model(x.to(device)), y.to(device))
            loss.backward()
            optimizer.step()
        metrics = evaluate(model, val, labels, device)
        score = metrics["macro avg"]["f1-score"]
        print(epoch+1, score)
        if score > best:
            best = score
            torch.save(dict(state=model.state_dict(), labels=labels, mapping=mapping,
                            crop=args.crop, arch=args.arch, fingerprint=fingerprint), path)
            path.with_suffix(".val.json").write_text(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
