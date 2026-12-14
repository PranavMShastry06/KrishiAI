"""Cache a spaced review panel from Shinde et al., CC BY 4.0, AgML mirror."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from pathlib import Path
import requests
from PIL import Image, ImageOps

ROOT = Path("datasets/soy-mh")
REV = "8cccf101c7b07b1c72daa0f4cea6f45e51c11db5"
DATASET = "Project-AgML/MH_SoyaHealthVision_disease_classification_leaf"
NAMES = {0:"chewing", 1:"frog_eye", 2:"healthy", 4:"rust"}


def fetch(pair):
    path, url = pair
    if path.exists():
        return
    if REV not in url or not url.startswith("https://datasets-server.huggingface.co/"):
        raise ValueError("Unexpected mirror revision")
    try:
        reply = requests.get(url, timeout=60)
        reply.raise_for_status()
        with Image.open(BytesIO(reply.content)) as im:
            im.verify()
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_bytes(reply.content)
    except Exception as e:
        print(path.name, type(e).__name__, flush=True)


def main():
    groups = {k:[] for k in NAMES}
    with requests.Session() as client:
        for offset in range(0,2782,60):
            r = client.get("https://datasets-server.huggingface.co/rows",
                           params=dict(dataset=DATASET, config="default", split="train",
                                       offset=offset,length=min(26,2782-offset)),timeout=90)
            if not r.ok:
                print(offset, r.status_code, flush=True)
                continue
            data = r.json()
            for entry in data["rows"]:
                label = entry["row"]["label"]
                if label in groups:
                    groups[label].append((ROOT/NAMES[label]/f"{entry['row_idx']:04}.jpg",
                                          entry["row"]["image"]["src"]))
    print({k:len(g) for k,g in groups.items()},flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = []
        for key, group in groups.items():
            n = min(len(group), 60 if key in (0,2) else 30)
            jobs.extend(group[i*len(group)//n] for i in range(n))
        list(pool.map(fetch, jobs))
    print("Cached",sum(p.exists() for p,u in jobs),flush=True)


if __name__ == "__main__":
    main()
