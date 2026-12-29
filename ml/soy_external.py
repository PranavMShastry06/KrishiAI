"""Independent Brazil challenge for the existing MH-SoyaHealthVision pilot."""
import json
from pathlib import Path
import requests
from ml.tea_fetch import download

SOURCE = ("soybean_insect_classification", "e980f16392c155f3b6be85af6cd22d924469cb0f")
INDIA = ("soybean_leaf_disease_classification","254a490245a7a7c706a55804231ba26547750517")
ROOT = Path("datasets/soy-brazil")
OUT = Path("artifacts/soy-brazil")


def fetch(source=SOURCE):
    ROOT.mkdir(exist_ok=True)
    name, rev = source
    path = ROOT/("snapshot.json" if source==SOURCE else "india.json")
    if not path.exists():
        url = f"https://huggingface.co/api/datasets/Project-AgML/{name}/revision/{rev}?blobs=true"
        reply = requests.get(url,timeout=45)
        reply.raise_for_status()
        path.write_text(json.dumps(reply.json()))
    meta = json.loads(path.read_text())
    if (meta["sha"]!=rev or meta["id"]!="Project-AgML/"+name or
            meta["cardData"]["license"]!="cc-by-4.0"):
        raise ValueError("Review source and licence")
    for item in meta["siblings"]:
        if item["rfilename"].endswith(".parquet"):
            if source==INDIA and "00001-of-00006" not in item["rfilename"]:
                continue
            dest = ROOT/Path(item["rfilename"]).name
            download(dest,item,"soybean",source=source)
            yield dest


if __name__=="__main__":
    list(fetch())
