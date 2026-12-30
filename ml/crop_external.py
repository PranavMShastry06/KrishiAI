"""Independent species stress test only. Retain image-level licence credits privately."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import time

import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps
import requests
from ml.model import image_tensor

ROOT = Path('artifacts/final/external')
TAXA = ['Zea mays','Oryza sativa','Glycine max','Camellia sinensis',
        'Triticum aestivum','Solanum tuberosum','Gossypium hirsutum',
        'Helianthus annuus','Capsicum annuum','Columba livia']


def collect():
    ROOT.mkdir(parents=True,exist_ok=True)
    for species in TAXA:
        manifest = ROOT/(species+'.json')
        if manifest.exists():
            continue
        time.sleep(1.1)
        response = requests.get('https://api.inaturalist.org/v1/observations',
            params=dict(taxon_name=species, quality_grade='research', photo_license='cc-by',
                        per_page=150, order_by='id'), timeout=40)
        response.raise_for_status()
        people, rows = set(), []
        for obs in response.json()['results']:
            if obs['taxon']['name'] != species or obs['user']['id'] in people:
                continue
            photo = obs['photos'][0]
            if photo['license_code'] != 'cc-by' or not photo['url'].startswith('https://'):
                continue
            people.add(obs['user']['id'])
            rows.append(dict(id=obs['id'], group=obs['user']['id'], species=species,
                             url=photo['url'].replace('/square.', '/medium.'),
                             licence='cc-by', attribution=photo['attribution']))
            if len(rows)==32:
                break
        manifest.write_text(json.dumps(rows))
        print(species,len(rows),flush=True)


def download(row):
    path = ROOT/(str(row['id'])+'.jpg')
    try:
        raw = path.read_bytes() if path.exists() else requests.get(row['url'],timeout=16).content
        with Image.open(io.BytesIO(raw)) as photo:
            photo.verify()
        path.write_bytes(raw)
        return dict(row,sha256=hashlib.sha256(raw).hexdigest(),path=str(path))
    except (OSError,ValueError,requests.RequestException):
        return None


def evaluate():
    session = ort.InferenceSession('artifacts/final/trial.onnx',providers=['CPUExecutionProvider'])
    result, accepted, seen = {}, [], []
    for species in TAXA:
        meta = ROOT/(species+'.json')
        cases = json.loads(meta.read_text())
        counts = Counter()
        with ThreadPoolExecutor(3) as pool:
            for row in pool.map(download,cases):
                if not row:
                    continue
                with Image.open(row['path']) as photo:
                    rgb = ImageOps.exif_transpose(photo).convert('RGB')
                a = np.asarray(rgb.convert('L').resize((17,16)))
                h = int.from_bytes(np.packbits(a[:,1:]>a[:,:-1]).tobytes(),'big')
                if any((h ^ prev).bit_count()<=10 for prev in seen):
                    continue
                seen.append(h)
                accepted.append(row)
                logits = session.run(None,{'image':image_tensor(rgb)[None].numpy()})[0][0]
                p = np.exp(logits-logits.max())
                counts[int(p.argmax()) if p.max()/p.sum()>=.90 else 4]+=1
        result[species] = [counts[i] for i in range(5)]
        print(species,result[species],flush=True)
    (ROOT/'credited.json').write_text(json.dumps(accepted))
    (ROOT/'counts.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    collect()
    evaluate()
