"""Second soybean evaluation panel, disjoint from the initial sample ranges."""
from concurrent.futures import ThreadPoolExecutor
import time
import requests

from ml.soy_mh import DATASET, ROOT, fetch

RANGES = {0:[30,90,150,210,270,330,390,450,510],
          2:[875,935,999],
          4:[1830,1895,1950,2016,2070,2130,2195]}


def main():
    with requests.Session() as client, ThreadPoolExecutor(max_workers=2) as pool:
        for label, starts in RANGES.items():
            for offset in starts:
                folder = {0:"chewing",2:"healthy",4:"rust"}[label]
                jobs = []
                for retry in range(3):
                    r = client.get("https://datasets-server.huggingface.co/rows",
                        params=dict(dataset=DATASET,config="default",split="train",offset=offset,length=12),timeout=60)
                    if r.status_code != 429:
                        break
                    time.sleep(65)
                r.raise_for_status()
                for entry in r.json()["rows"][::2 if label==2 else 3]:
                    if entry["row"]["label"] != label:
                        continue
                    path = ROOT.parent / "soy-fresh" / folder / f"{entry['row_idx']:04}.jpg"
                    if (ROOT / folder / path.name).exists():
                        raise ValueError("First panel overlap")
                    jobs.append((path,entry["row"]["image"]["src"]))
                list(pool.map(fetch, jobs))
                print(offset,len(jobs),flush=True)


if __name__ == "__main__":
    main()
