"""Fixed-budget comparison, calibrated on grouped validation only."""
import json
import time
import torch
import torch.nn.functional as F
from sklearn.metrics import classification_report, confusion_matrix
from ml.crop_trial import OUT, audit, network, tensor, save
from ml.crop_external import TAXA

device='mps' if torch.backends.mps.is_available() else 'cpu'
torch.set_num_threads(3)


def trunk(name):
    weights=torch.load('artifacts/'+name+'.pt',map_location='cpu',weights_only=True)
    model=network(weights['arch'],len(weights['labels']))
    model.load_state_dict(weights['state'])
    return torch.nn.Sequential(model.features,model.avgpool,torch.nn.Flatten()).eval().to(device)


@torch.no_grad()
def encode(model,paths,augment=False):
    features=[]
    for start in range(0,len(paths),8):
        x=torch.stack([tensor(p,augment) for p in paths[start:start+8]])
        if augment:
            x=x[:,:,22:-22,22:-22]
            x=F.interpolate(x,size=224,mode='bilinear')
        features.append(F.normalize(model(x.to(device))).cpu())
    return torch.cat(features)


def measure(x,y,head,temp,centers,floor):
    prob=(head(x)/temp).softmax(1)
    score,pred=prob.max(1)
    pred[(score<.9)|((x*centers[pred]).sum(1)<floor)]=4
    accepted=pred!=4
    return dict(matrix=confusion_matrix(y,pred,labels=range(5)).tolist(),
        metrics=classification_report(y,pred,labels=range(4),zero_division=0,output_dict=True),
        coverage=accepted.float().mean().item(),accuracy=(pred==y).float().mean().item(),
        precision=float((pred[accepted]==y[accepted]).sum()/accepted.sum().clamp_min(1)))


def fit(rows,name):
    torch.manual_seed(72)
    model=trunk(name)
    def split(part):
        pairs=[(c,r['path']) for c,r in rows if r['split']==part]
        return [p for _,p in pairs],torch.tensor([c for c,_ in pairs])
    paths,y=split('train')
    valid,z=split('val')
    x=torch.cat([encode(model,paths),encode(model,paths,True)])
    y=y.repeat(2)
    v=encode(model,valid)
    centers=F.normalize(torch.stack([x[y==i].mean(0) for i in range(4)]))
    floor=torch.quantile((x*centers[y]).sum(1),.05)
    head=torch.nn.Linear(x.size(1),4)
    opt=torch.optim.AdamW(head.parameters(),lr=.015)
    schedule=torch.optim.lr_scheduler.CosineAnnealingLR(opt,35)
    best,epoch=100,0
    file=OUT/(name+'-router.pt')
    for e in range(35):
        for ids in torch.multinomial(1/y.bincount()[y],len(y),replacement=True).split(64):
            opt.zero_grad()
            F.cross_entropy(head(x[ids]),y[ids]).backward()
            opt.step()
        schedule.step()
        loss=F.cross_entropy(head(v),z).item()
        if loss<best:
            best,epoch=loss,e
            save(file,head.state_dict())
        elif e-epoch>=5:
            break
    head.load_state_dict(torch.load(file,weights_only=True))
    temp=min([.35,.5,.75,1.,1.5,2.],key=lambda t:F.cross_entropy(head(v)/t,z).item())
    out=measure(v,z,head,temp,centers,floor)
    out.update(epoch=epoch,temp=temp,floor=float(floor),parameters=sum(p.numel() for p in model.parameters())+sum(p.numel() for p in head.parameters()))
    save(OUT/(name+'-calibration.pt'),dict(temp=temp,centers=centers,floor=floor))
    print(name,out['matrix'],flush=True)
    return out


if __name__=='__main__':
    rows=audit()
    results={name:fit(rows,name) for name in ('rice','maize')}
    results['selected']=max(results,key=lambda n:results[n]['metrics']['macro avg']['f1-score'])
    (OUT/'comparison.json').write_text(json.dumps(results,indent=2)+'\n')


def evaluate_reserved():
    """Open the new test only for the validation winner. Report rejection separately."""
    from PIL import Image
    import numpy as np
    from sklearn.ensemble import ExtraTreesClassifier
    from sklearn.metrics import balanced_accuracy_score
    report=json.loads((OUT/'comparison.json').read_text())
    name=report['selected']
    config=torch.load(OUT/(name+'-calibration.pt'),weights_only=True)
    model=trunk(name)
    head=torch.nn.Linear(config['centers'].shape[1],4)
    head.load_state_dict(torch.load(OUT/(name+'-router.pt'),weights_only=True))
    rows=json.loads((OUT/'reserved/reserved.json').read_text())
    assert len(rows)==len(set(r['group'] for r in rows))
    labels=torch.tensor([min(TAXA.index(r['species']),4) for r in rows])
    start=time.perf_counter()
    features=encode(model,[r['path'] for r in rows])
    result=measure(features,labels,head,**config)
    result['mean_decode_embed_ms']=(time.perf_counter()-start)*1000/len(rows)
    # Deliberately discard the interior. A predictive border is evidence of confounding risk.
    def border(path):
        with Image.open(path) as im:
            rgb=np.asarray(im.convert('RGB').resize((32,32)))
        pixels=np.concatenate([rgb[:2],rgb[-2:]]).reshape(-1,3)
        return np.r_[pixels.mean(0),pixels.std(0)]
    data=audit()
    def side(part):
        return [(border(r['path']),c) for c,r in data if r['split']==part]
    x,y=zip(*side('train'))
    v,z=zip(*side('val'))
    baseline=ExtraTreesClassifier(n_estimators=100,random_state=72,class_weight='balanced').fit(x,y)
    result['border_balanced_accuracy']=balanced_accuracy_score(z,baseline.predict(v))
    (OUT/'reserved-report.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['matrix'],result['border_balanced_accuracy'])
