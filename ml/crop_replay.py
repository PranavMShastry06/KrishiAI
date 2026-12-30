"""Laptop-only experiment. Never dispatch an unsupported or rejected input to a crop model."""
import json
from pathlib import Path

import numpy as np
import onnxruntime as ort
import torch
from torch import nn

from ml.crop_trial import CROPS, OUT
from ml.export_mobile import decision, runtime_options
from ml.model import network, image_tensor
from ml.offline_panel import picker
from ml.pilot import crop_panel
from ml.tea_photo import plain_backing


@torch.no_grad()
def replay():
    torch.set_num_threads(2)
    rice = torch.load('artifacts/rice.pt', map_location='cpu', weights_only=True)
    base = network(rice['arch'], len(rice['labels']))
    base.load_state_dict(rice['state'])
    model = nn.Sequential(base.features, base.avgpool, nn.Flatten(), nn.Linear(576, 4)).eval()
    model[-1].load_state_dict(torch.load(OUT/'crop.pt', weights_only=True)['head'])
    temperature = json.loads((OUT/'trial.json').read_text())['temperature']
    router = ort.InferenceSession(str(OUT/'trial.onnx'), providers=['CPUExecutionProvider'])
    assets = Path('artifacts/mobile')
    counts = {}
    for index, crop in enumerate(CROPS):
        session = ort.InferenceSession(str(assets/f'{crop}.onnx'), runtime_options(crop),
                                       providers=['CPUExecutionProvider'])
        meta = json.loads((assets/f'{crop}.json').read_text())
        matrix = np.zeros((len(meta['labels']), len(meta['labels'])+1),dtype=int)
        routed = 0
        for row in crop_panel(crop):
            if row['split'] != 'test':
                continue
            photo = picker(row['path'])
            tensor = image_tensor(photo)[None]
            feed = {'image':tensor.numpy()}
            expected = (model(tensor)/temperature).softmax(1)
            actual = torch.from_numpy(router.run(None, feed)[0]).softmax(1)
            torch.testing.assert_close(actual,expected,rtol=0,atol=2e-5)
            assert (actual.max() >= .90) == (expected.max() >= .90)
            assert actual.argmax() == expected.argmax()
            pred = len(meta['labels'])
            # A wrong route is a failed chain. Never use the true label to rescue it.
            if actual.max() >= .90 and actual.argmax() == index:
                routed += 1
                if crop != 'tea' or plain_backing(photo):
                    label, familiar, confident = decision(session.run(None,feed),meta)
                    if familiar and confident:
                        pred = label
            matrix[meta['labels'].index(row['label']),pred]+=1
        counts[crop] = dict(labels=meta['labels'], matrix=matrix.tolist(), routed=routed,
                            correct=int(matrix.trace()), completed=int(matrix[:,:-1].sum()))
        print(crop,counts[crop],flush=True)
    (OUT/'chain.json').write_text(json.dumps(counts,indent=2)+'\n')


if __name__ == '__main__':
    replay()
