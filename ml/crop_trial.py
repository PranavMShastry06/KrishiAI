"""Quarantined four-way transfer trial. Never write to the production export directory."""
import hashlib
import io
import json
import time
import zipfile
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageOps
from sklearn.metrics import classification_report, confusion_matrix
from torch import nn

from ml.model import network, tensor, image_tensor
from ml.pilot import crop_panel, reviewed, save

OUT = Path('artifacts/final')
CROPS = ['maize', 'rice', 'soybean', 'tea']


def audit():
    # Keep the original capture partitions. Quarantine perceptual collisions across groups.
    rows = [(i, r) for i, c in enumerate(CROPS) for r in crop_panel(c)]
    for i, path in [(2, 'soy-brazil/challenge'), (3, 'tea/field')]:
        rows.extend((i, dict(r, split='external')) for r in reviewed(Path(f'artifacts/{path}.csv')))
    hashes, blocked = [], set()
    for i, (crop, row) in enumerate(rows):
        with Image.open(row['path']) as photo:
            a = np.asarray(ImageOps.exif_transpose(photo).convert('L').resize((17, 16)))
        h = int.from_bytes(np.packbits(a[:, 1:] > a[:, :-1]).tobytes(), 'big')
        for j, old in enumerate(hashes):
            other, prev = rows[j]
            if (h ^ old).bit_count() <= 10 and (other, prev['group']) != (crop, row['group']):
                blocked.update([i, j])
        hashes.append(h)
    print('quarantined', len(blocked), flush=True)
    return [(c, r) for j, (c, r) in enumerate(rows) if j not in blocked]


def trial():
    OUT.mkdir(exist_ok=True, parents=True)
    torch.manual_seed(91)
    torch.set_num_threads(3)
    rows = audit()
    device = 'mps' if torch.backends.mps.is_available() else 'cpu'
    path = Path('artifacts/rice.pt')
    assert hashlib.sha256(path.read_bytes()).hexdigest() == json.loads(
        Path('docs/metrics/checkpoints.json').read_text())[path.name]
    weights = torch.load(path, map_location='cpu', weights_only=True)
    backbone = network(weights['arch'], len(weights['labels']))
    backbone.load_state_dict(weights['state'])
    # Only use the frozen convolutional trunk. Discard the rice classification head.
    model = nn.Sequential(backbone.features, backbone.avgpool, nn.Flatten(),
                          nn.Linear(576, 4)).eval().to(device)

    @torch.no_grad()
    def embed(images):
        return torch.cat([model[:-1](torch.stack(images[i:i+8]).to(device)).cpu()
                          for i in range(0, len(images), 8)])

    def data(split):
        pairs = [(c, r) for c, r in rows if r['split'] == split]
        y = torch.tensor([c for c, _ in pairs])
        print(device, split, y.bincount().tolist(), flush=True)
        chunks = [embed([tensor(r['path']) for _, r in pairs[i:i+32]]) for i in range(0, len(pairs), 32)]
        return torch.cat(chunks), y

    x, y = data('train')
    v, vy = data('val')
    head = model[-1].cpu()
    optimizer = torch.optim.AdamW(head.parameters(), lr=.003)
    best, stale = float('inf'), 0
    for epoch in range(80):
        sampled = torch.multinomial(1 / y.bincount()[y], len(y), replacement=True)
        for ids in sampled.split(32):
            optimizer.zero_grad()
            nn.functional.cross_entropy(head(x[ids]), y[ids]).backward()
            optimizer.step()
        loss = nn.functional.cross_entropy(head(v), vy).item()
        if loss < best:
            best, stale = loss, 0
            save(OUT / 'crop.pt', dict(head=head.state_dict(), epoch=epoch))
        else:
            stale += 1
            if stale >= 8:
                break
    state = torch.load(OUT / 'crop.pt', weights_only=True)
    head.load_state_dict(state['head'])
    temp = min([.5, .75, 1., 1.25, 1.5, 2., 3.],
               key=lambda t: nn.functional.cross_entropy(head(v)/t, vy).item())

    def predict(features):
        scores, pred = (head(features) / temp).softmax(1).max(1)
        return torch.where(scores >= .90, pred, 4).tolist()

    report = dict(order=CROPS+['reject'], epoch=state['epoch'], temperature=temp,
                  train=y.bincount().tolist(), val=vy.bincount().tolist(), deployment=False)
    for split in ['test', 'external']:
        f, labels = data(split)
        pred = predict(f)
        ids = labels.unique().tolist()
        report[split] = dict(matrix=confusion_matrix(labels, pred, labels=list(range(5))).tolist(),
                             metrics=classification_report(labels, pred, labels=ids,
                                                           output_dict=True, zero_division=0))
    # Crop-level negative controls only. No use of disputed pest labels.
    tomatoes, seen = [], set()
    for archive in sorted(Path('datasets/tlid-review').glob('*.zip')):
        assert hashlib.sha256(archive.read_bytes()).hexdigest() == archive.stem
        with zipfile.ZipFile(archive) as z:
            for name in sorted(z.namelist())[:25]:
                raw = z.read(name)
                key = hashlib.sha256(raw).digest()
                if key not in seen:
                    seen.add(key)
                    with Image.open(io.BytesIO(raw)) as im:
                        tomatoes.append(image_tensor(im.convert('RGB')))
    report['tomato'] = np.bincount(predict(embed(tomatoes)), minlength=5).tolist()
    report['flat'] = predict(embed([torch.full((3,224,224), value) for value in [-2.,0.,2.]]))
    model.cpu()
    with torch.no_grad():
        head.weight.div_(temp)
        head.bias.div_(temp)
    import onnxruntime as ort
    graph = OUT / 'trial.onnx'
    sample = tensor(rows[0][1]['path'])[None]
    torch.onnx.export(model, sample, graph, dynamo=False, opset_version=17, input_names=['image'])
    session = ort.InferenceSession(str(graph), providers=['CPUExecutionProvider'])
    parity, times = [], []
    for _, row in rows:
        if row['split'] != 'test':
            continue
        image = tensor(row['path'])[None]
        start = time.perf_counter()
        logits = session.run(None, {'image':image.numpy()})[0]
        times.append((time.perf_counter()-start)*1000)
        parity.append(float(np.abs(logits-model(image).detach().numpy()).max()))
    report.update(max_logit_error=max(parity), median_ms=float(np.median(times)), bytes=graph.stat().st_size)
    print(json.dumps(report))
    (OUT/'trial.json').write_text(json.dumps(report, indent=2))


if __name__ == '__main__':
    trial()
