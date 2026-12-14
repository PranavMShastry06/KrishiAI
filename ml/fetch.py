"""Download checksum-verified public v1 ZIPs, keeping archives outside raw."""
import hashlib
from pathlib import Path
from zipfile import ZipFile
import requests

for crop, code in [('maize','3myfctrgk3'),('soybean','bycbh73438'),('rice','hnfjs42d5g')]:
    response = requests.get(f'https://data.mendeley.com/public-api/datasets/{code}/files',
                            params=dict(folder_id='root',version=1),timeout=30,
                            headers={'Accept':'application/vnd.mendeley-public-dataset.1+json'})
    response.raise_for_status()
    for item in response.json():
        info = item.get('content_details',{})
        print(crop,item.get('filename'),info.get('size'),flush=True)
        if not item.get('filename','').lower().endswith('.zip') or info['size']>500_000_000:
            continue
        sha = info['sha256_hash']
        if len(bytes.fromhex(sha)) != 32:
            raise ValueError('Invalid digest')
        archive = Path('datasets') / (sha+'.zip')
        if not archive.exists():
            with requests.get(info['download_url'],stream=True,timeout=90) as reply:
                reply.raise_for_status()
                with archive.open('xb') as f:
                    for chunk in reply.iter_content(1024*256):
                        f.write(chunk)
        with archive.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=sha:
                raise ValueError('Checksum mismatch')
        root = Path('datasets/raw',crop,code).resolve()
        with ZipFile(archive) as z:
            if sum(m.file_size for m in z.infolist())>1_500_000_000:
                raise ValueError('Review expanded size')
            for m in z.infolist():
                path = (root / m.filename).resolve()
                if not path.is_relative_to(root) or ':' in m.filename or path.suffix.lower() not in {'.jpg','.jpeg','.png','.webp'}:
                    continue
                if path.exists():
                    continue
                path.parent.mkdir(parents=True,exist_ok=True)
                data = z.read(m)
                with path.open('xb') as f:
                    f.write(data)
        print('Verified',sha,flush=True)
