"""Reserve new CC0 observations, excluding the earlier challenge's observers."""
import json
from concurrent.futures import ThreadPoolExecutor
from ml import crop_external as source

root = source.ROOT.parent/'reserved'
if __name__=='__main__':
    root.mkdir(exist_ok=True)
    prior = json.loads((source.ROOT/'credited.json').read_text())
    seen = {r['group'] for r in prior}
    source.ROOT = root
    import time
    import requests
    import numpy as np
    from PIL import Image
    rows = []
    hashes = []
    for species in source.TAXA:
        path = root/(species+'.json')
        if not path.exists():
            time.sleep(1.2)
            response = requests.get('https://api.inaturalist.org/v1/observations',
                params=dict(taxon_name=species,quality_grade='research',photo_license='cc0',
                            per_page=150,order_by='id'),timeout=35)
            response.raise_for_status()
            choices = []
            for obs in response.json()['results']:
                if obs['taxon']['name'] != species or obs['user']['id'] in seen:
                    continue
                photo=obs['photos'][0]
                if photo['license_code']!='cc0' or not photo['url'].startswith('https://'):
                    continue
                seen.add(obs['user']['id'])
                choices.append(dict(id=obs['id'],group=obs['user']['id'],species=species,
                    licence='cc0',attribution=photo['attribution'],url=photo['url'].replace('/square.','/medium.')))
                if len(choices)==20:
                    break
            path.write_text(json.dumps(choices))
        choices=json.loads(path.read_text())
        seen.update(r['group'] for r in choices)
        with ThreadPoolExecutor(4) as pool:
            for row in pool.map(source.download,choices):
                if not row:
                    continue
                with Image.open(row['path']) as im:
                    a=np.asarray(im.convert('L').resize((17,16)))
                h=int.from_bytes(np.packbits(a[:,1:]>a[:,:-1]).tobytes(),'big')
                if all((h^p).bit_count()>10 for p in hashes):
                    hashes.append(h)
                    rows.append(row)
        print(species,len(rows),flush=True)
    (root/'reserved.json').write_text(json.dumps(rows))
