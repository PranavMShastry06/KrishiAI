"""Train candidate heads on a reviewed panel. Never open the external sets here."""
import hashlib
import json
from pathlib import Path

import torch
import torch.nn.functional as F
from torchvision import transforms as T

from ml.model import MODELS, network, tensor
from ml.pilot import latency, metrics, reviewed, save
from ml.secondary import calibrate
from ml.tea_review import LABELS, OUT

APPROVED = "755d510b4c00e03e1364150919554a6ac6174a32da5882c4874e303bc4ab52d4"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def panel(path, approved):
    if digest(path) != approved:
        raise ValueError("Unreviewed manifest")
    data = reviewed(path)
    for part in {r["split"] for r in data}:
        for label in LABELS:
            if sum(r["label"] == label and r["split"] == part for r in data) < 3:
                raise ValueError(f"Missing examples for {part} {label}")
    return data


@torch.no_grad()
def embed(model, data, device, views=1):
    """Bound memory by processing sixteen images at a time, caching only embeddings."""
    xs, ys = [], []
    model.features.to(device).eval()
    augment = T.Compose([T.RandomHorizontalFlip(), T.RandomVerticalFlip(),
                         T.RandomAffine(30, scale=(1., 1.65), fill=[1.6]*3,
                                        interpolation=T.InterpolationMode.BILINEAR)])
    for i in range(0, len(data), 16):
        batch = data[i:i+16]
        images = [tensor(r["path"]) for r in batch]
        for n in range(views):
            x = torch.stack([augment(im) if n else im for im in images])
            xs.append(model.avgpool(model.features(x.to(device))).flatten(1).cpu())
            ys.extend(LABELS.index(r["label"]) for r in batch)
    model.cpu()
    return torch.cat(xs), torch.tensor(ys)


def passes(report):
    return (report["macro avg"]["f1-score"] >= .70 and report["false_alerts"] == 0
            and report["accepted_damage_correct"] >= .5 * report["damage_only"] > 0
            and report["correct_accepted"] >= .85 * report["accepted"] > 0)


@torch.no_grad()
def evaluate(head, x, y, meta, usable=None):
    logits = head(x)
    score, pred = logits.softmax(1).max(1)
    sim = (F.normalize(x) @ meta["centroids"].T).amax(1)
    accepted = (sim >= meta["min_similarity"]) & (score >= meta["threshold"])
    if usable is not None:
        accepted &= usable
    report = metrics(y, pred, LABELS)
    damage = y == LABELS.index("punctures")
    alert = pred == LABELS.index("punctures")
    report.update(accepted=int(accepted.sum()), correct_accepted=int((accepted & (y==pred)).sum()),
                  coverage=float(accepted.float().mean()), damage_only=int(damage.sum()),
                  accepted_damage_correct=int((damage & accepted & alert).sum()),
                  false_alerts=int((~damage & alert & accepted).sum()),
                  raw_false_alerts=int((~damage & alert).sum()),
                  nll=F.cross_entropy(logits,y).item())
    report["passes"] = passes(report)
    return report


def fit(arch, data, root, device, fingerprint, views=5):
    torch.manual_seed(20261230)
    model = network(arch, len(LABELS), True).eval()
    train, val = ([r for r in data if r["split"] == k] for k in ("train", "val"))
    x,y = embed(model,train,device,views)
    v,t = embed(model,val,device)
    save(root/f"{arch}-features.pt",(x,y,v,t))
    head = model.classifier
    opt = torch.optim.AdamW(head.parameters(), lr=.002)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=40)
    best, stale = -1, 0
    checkpoint = root/f"{arch}-best.pt"
    for epoch in range(1,41):
        head.train()
        for ids in torch.randperm(len(y)).split(32):
            opt.zero_grad()
            loss = F.cross_entropy(head(x[ids]), y[ids], weight=1/y.bincount().float())
            loss.backward()
            opt.step()
        schedule.step()
        head.eval()
        with torch.no_grad():
            score = metrics(t, head(v).argmax(1), LABELS)["macro avg"]["f1-score"]
        stale += 1
        if score > best:
            best, stale, best_epoch = score, 0, epoch
            save(checkpoint, head.state_dict())
        if stale >= 8:
            break
    head.load_state_dict(torch.load(checkpoint,weights_only=True))
    calibration = calibrate(head,v,t)
    centers = F.normalize(torch.stack([F.normalize(x[y==i]).mean(0) for i in range(len(LABELS))]))
    similarity = (F.normalize(v) @ centers.T).amax(1)
    cutoff = float(torch.quantile(similarity, .05))
    with torch.no_grad():
        scores, pred = head(v).softmax(1).max(1)
    false = scores[(t!=0) & (pred==0) & (similarity>=cutoff)]
    threshold = min(1., max(.70, float(false.max()) + .01)) if len(false) else .70
    meta = dict(arch=arch, labels=list(LABELS), crop="tea", experimental=True,
                mapping=dict(punctures="Tea mosquito bug",healthy="",non_insect=""),
                threshold=threshold, min_similarity=cutoff, centroids=centers,
                calibration=calibration, fingerprint=fingerprint)
    path = root/f"{arch}.pt"
    save(path,dict(meta,state=model.state_dict()))
    result = evaluate(head,v,t,meta)
    result.update(arch=arch,device=device,checkpoint=digest(path),bytes=path.stat().st_size,
                  epoch=best_epoch,epochs_run=epoch,calibration=calibration,threshold=threshold,
                  min_similarity=cutoff,median_ms=latency(model,val[0]["path"]))
    path.with_suffix(".json").write_text(json.dumps(result,indent=2))
    print(arch,result["matrix"],result["macro avg"],result["threshold"],
          result["accepted_damage_correct"],result["correct_accepted"],result["accepted"],flush=True)
    return result


def run(data,approved,tag,views=5):
    torch.hub.set_dir("artifacts/torch-cache")
    torch.set_num_threads(2)
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    fingerprint = approved[:12]+"-"+tag
    root = OUT/fingerprint
    root.mkdir(exist_ok=True)
    for arch in MODELS:
        if not (root/f"{arch}.json").is_file():
            print(arch,device,flush=True)
            try:
                fit(arch,data,root,device,fingerprint,views)
            except (RuntimeError,NotImplementedError):
                if device=="cpu":
                    raise
                print("Retrying on CPU",flush=True)
                fit(arch,data,root,"cpu",fingerprint,views)


if __name__ == "__main__":
    run(panel(OUT/"development.csv",APPROVED),APPROVED,"paper")
