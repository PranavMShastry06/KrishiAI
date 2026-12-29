"""Prospective soybean head experiment. Never writes to the deployment."""
import json
from pathlib import Path
import torch
from torch.nn import functional as F

from ml.model import network
from ml.pilot import reviewed, save, metrics
from ml.secondary import approved_run
from ml.soy_external import OUT
from ml.tea_train import digest

BASE = Path("artifacts/soybean.pt")
MANIFEST = Path("ml/soybean_fresh.csv")
CANDIDATE = OUT/"head.pt"


def original():
    if digest(BASE)!=json.loads(Path("docs/metrics/checkpoints.json").read_text())[BASE.name]:
        raise ValueError("Unreviewed soybean baseline")
    meta = torch.load(BASE, map_location="cpu",weights_only=True)
    if approved_run(MANIFEST)!="eb38ffc51483" or meta["labels"]!=["chewing","healthy","non_insect"]:
        raise ValueError("Check approved source and class order")
    model = network(meta["arch"],3).eval()
    model.load_state_dict(meta.pop("state"))
    return model,meta


@torch.no_grad()
def features(model, data, device, views=1):
    """Retain the production RGB view and add training-only orientations."""
    from ml.model import tensor
    from torchvision import transforms as T
    x,y = [],[]
    model.features.to(device)
    transforms = T.Compose([T.RandomHorizontalFlip(),T.RandomVerticalFlip(),
                            T.RandomResizedCrop(224,scale=(.72,1.),ratio=(.85,1.15))])
    for i in range(0,len(data),8):
        batch = data[i:i+8]
        raw = [tensor(r["path"]) for r in batch]
        for view in range(views):
            inputs = torch.stack([transforms(t) if view else t for t in raw])
            x.append(model.avgpool(model.features(inputs.to(device))).flatten(1).cpu())
            y.extend(["chewing","healthy","non_insect"].index(r["label"]) for r in batch)
    model.cpu()
    return torch.cat(x),torch.tensor(y)


@torch.no_grad()
def evaluate(model, meta, x, y):
    score,pred = model.classifier(x).softmax(1).max(1)
    sim = (F.normalize(x) @ meta["centroids"].T).amax(1)
    accepted = (score>=meta["threshold"]) & (sim>=meta["min_similarity"])
    report = metrics(y,pred,meta["labels"])
    report.update(accepted=int(accepted.sum()), correct_accepted=int((accepted & (y==pred)).sum()),
                  damage_only=int((y==0).sum()), accepted_damage_correct=int(((y==0)&accepted&(pred==0)).sum()),
                  correct_controls=int(((y!=0)&accepted&(pred==y)).sum()),
                  false_alerts=int(((y!=0)&accepted&(pred==0)).sum()),
                  rejected_similarity=int((sim<meta["min_similarity"]).sum()))
    return report


def fit(device):
    torch.set_num_threads(2)
    model,meta = original()
    data = reviewed(MANIFEST)
    train,val = [[r for r in data if r["split"]==s] for s in ("train","val")]
    torch.manual_seed(20261230)
    x,y = features(model,train,device,8)
    v,t = features(model,val,"cpu")
    head = model.classifier
    head[-1].reset_parameters()
    opt = torch.optim.AdamW(head.parameters(),lr=.002)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(opt,T_max=40)
    best,stale = float("inf"),0
    temp = meta["calibration"]["temperature"]
    for epoch in range(1,41):
        head.train()
        for ids in torch.randperm(len(y)).split(16):
            loss = F.cross_entropy(head(x[ids]),y[ids],weight=1/y.bincount().float())
            opt.zero_grad()
            loss.backward()
            opt.step()
        schedule.step()
        head.eval()
        with torch.no_grad():
            nll = F.cross_entropy(head(v)/temp,t).item()
        stale+=1
        if nll<best:
            best,stale,best_epoch = nll,0,epoch
            save(OUT/"best.pt",head.state_dict())
        if stale>=6:
            break
    head.load_state_dict(torch.load(OUT/"best.pt",weights_only=True))
    with torch.no_grad():
        head[-1].weight.div_(temp)
        head[-1].bias.div_(temp)
    meta.update(fingerprint="eb38ffc51483-views8",calibration=dict(temperature=temp,validation_nll=best))
    save(CANDIDATE,dict(meta,state=model.state_dict()))
    report = evaluate(model,meta,v,t)
    report.update(device=device,epoch=best_epoch,epochs_run=epoch,checkpoint=digest(CANDIDATE),validation_nll=best)
    (OUT/"candidate.json").write_text(json.dumps(report,indent=2))
    print(report["matrix"],report["accepted_damage_correct"],report["correct_accepted"],best)


if __name__=="__main__":
    OUT.mkdir(exist_ok=True,parents=True)
    if CANDIDATE.exists():
        raise FileExistsError("Preserving private candidate")
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    try:
        fit(device)
    except (RuntimeError,NotImplementedError):
        if device=="cpu" or CANDIDATE.exists():
            raise
        fit("cpu")


def compare(rows, name):
    """Same tensors, one frozen encoder, two heads. Both evaluate every row."""
    torch.set_num_threads(2)
    model,meta = original()
    report = json.loads((OUT/"candidate.json").read_text())
    if digest(CANDIDATE)!=report["checkpoint"]:
        raise ValueError("Changed candidate")
    other = torch.load(CANDIDATE,weights_only=True,map_location="cpu")
    for key in ("threshold","min_similarity","labels","mapping","crop"):
        if other[key]!=meta[key]:
            raise ValueError(key)
    if not torch.equal(meta["centroids"],other["centroids"]):
        raise ValueError("Changed reference centroids")
    for key,value in model.features.state_dict().items():
        if not torch.equal(other["state"]["features."+key],value):
            raise ValueError("Changed backbone")
    x,y = features(model,rows,"cpu")
    results = {"baseline":evaluate(model,meta,x,y)}
    model.load_state_dict(other["state"])
    results["candidate"] = evaluate(model,other,x,y)
    for key,r in results.items():
        print(name,key,r["matrix"],r["accepted_damage_correct"],r["correct_controls"],
              r["false_alerts"],r["accepted"],r["correct_accepted"])
    (OUT/(name+".json")).write_text(json.dumps(results,indent=2))
    return results


def regression():
    return compare([r for r in reviewed(MANIFEST) if r["split"]=="test"],"regression")


def improves(results):
    """Apply the same numeric gates and require gains without control loss."""
    from ml.tea_train import passes
    old,new = results["baseline"],results["candidate"]
    return (passes(new) and new["damage_only"]==old["damage_only"]
            and new["accepted_damage_correct"]>old["accepted_damage_correct"]
            and new["correct_controls"]>=old["correct_controls"])
