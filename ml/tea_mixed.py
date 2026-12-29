"""Second study after failure on a competing condition missing in teaLeafBD."""
import random
from zipfile import ZipFile

from ml.tea_assam import B, OUT, ROOT, files, representatives, choose
from ml.tea_review import shortlist, DROP_A, sheets, manifest
from ml.tea_audit import pairs


def prepare():
    pool = representatives()
    prior = choose(pool.copy(),[45,35,10,10,10,10],20261230)
    seen = {r["group"] for r in prior}
    random.Random(123).shuffle(pool)
    selected = []
    # Gaps separate acquisition index ranges. They cannot prove garden identity.
    blocks = [("test",1101,1500,[40,32,11,8,8,8]),
              ("val",801,1050,[24,18,9,6,6,6]),
              ("train",1,750,[85,64,35,18,18,18])]
    for split,start,end,sizes in blocks:
        for label,n in zip(B,sizes,strict=True):
            for r in pool:
                if (r["label"]!=label or r["group"] in seen or
                        not start<=int(r["group"][-4:])<=end):
                    continue
                if any((r["dhash"]^s["dhash"]).bit_count()<=4 for s in selected):
                    continue
                selected.append(dict(r,split=split))
                n-=1
                if not n:
                    break
    with ZipFile(next(files("B"))[0]) as z:
        for r in selected:
            path = ROOT/"originals"/(r["id"]+".jpg")
            if not path.exists():
                path.write_bytes(z.read(r["name"]))
            r["path"] = path.as_posix()
    return selected


DROP = {3,6,10,15,20,26,27,28,60,75,82,84,97,102,105,115,127,132,146,147,
        149,157,158,159,165,171,175,177,178,181,184,203,214,238,252,263,270,285,296}


def lock(data):
    review = [r for i,r in enumerate(shortlist()) if i not in DROP_A]
    review.extend(r for i,r in enumerate(data) if i not in DROP)
    if next(pairs(review),None) or len({r["pixels"] for r in review}) != len(review):
        raise ValueError("New near or exact match")
    manifest([r for r in review if r["split"]!="test"],set(),OUT/"mixed.csv")
    manifest([r for r in review if r["split"]=="test"],set(),OUT/"test.csv")
    manifest(review,set(),OUT/"panel.csv")


if __name__=="__main__":
    data = prepare()
    sheets(data,"mixed",78)
    lock(data)

DEV = "927454bd33adbcb016bba86a2b77191d58a7fb33cdda335f114e20152160b6f9"
TEST = "61560200292445cffeef5c37e1a05d06dc0fbe861cad3b38651a1ca7067211df"
PANEL = "6fbde05f2bb8a9fb99b56b7bdb5619d5921ef73fc0273f9b030cbe88c3de8187"


def train():
    from ml.tea_train import run, panel
    run(panel(OUT/"mixed.csv",DEV),DEV,"mixed")
