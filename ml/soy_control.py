"""Supplement soybean disease controls without changing the reviewed main panel."""
from ml.soy_mh import ROOT, DATASET, fetch
from concurrent.futures import ThreadPoolExecutor
import requests

if __name__ == "__main__":
    with requests.Session() as client, ThreadPoolExecutor(max_workers=2) as pool:
        for offset in (585, 625, 665, 705, 745, 785, 825):
            response = client.get("https://datasets-server.huggingface.co/rows",
                params=dict(dataset=DATASET,config="default",split="train",offset=offset,length=18),timeout=45)
            response.raise_for_status()
            jobs = [(ROOT.parent/"soy-control"/"brown_spot"/f"{r['row_idx']:04}.jpg",r["row"]["image"]["src"])
                    for r in response.json()["rows"][::3] if r["row"]["label"] == 5]
            list(pool.map(fetch, jobs))
            print(offset,len(jobs),flush=True)

