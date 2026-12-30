"""Copy credited local demo photos for the private UI, excluding source paths."""
import csv
import hashlib
from pathlib import Path
import shutil


def prepare():
    dest = Path('mobile/assets/field')
    dest.mkdir(parents=True, exist_ok=True)
    source = Path('artifacts/demo7-samples')
    with (source/'index.csv').open(encoding='utf-8-sig') as stream:
        records = {row['file']: row for row in csv.DictReader(stream)}
    credits = []
    for key, name in zip(('maize','rice','soybean','tea'),
                         ('maize-healthy-1','rice-healthy-1','soybean-healthy-2','tea-healthy_leaves-1'),
                         strict=True):
        row = records[name+'.jpg']
        path = source/'images'/row['file']
        if hashlib.sha256(path.read_bytes()).hexdigest() != row['exported_sha256']:
            raise ValueError(key)
        credits.append(' · '.join(row[k] for k in ('file','credit','url','licence')))
        shutil.copyfile(path, dest/(key+'.jpg'))
    (dest/'credits.txt').write_text('\n\n'.join(credits))


if __name__ == '__main__':
    prepare()
