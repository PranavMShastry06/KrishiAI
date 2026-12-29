"""Prepare deterministic review sheets. Publisher labels alone never authorize training."""
from collections import Counter
import json
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
from ml.tea_audit import OUT, rows

LABELS = ("punctures", "healthy", "non_insect")
A = {"Helopeltis":0, "Healthy leaf":1, "Gray Blight":2, "Brown Blight":2,
     "Tea algal leaf spot":2, "Red spider":2}
B = {"Tea_Mosquito_Bug":0, "Healthy_leaves":1, "Blister_Blight":2,
     "Brown_Blight":2, "Leaf_Red_Rust":2, "Red_Spider_Mite":2}


def shortlist():
    # Split by entire acquisition day across cameras. Quarantine BOTH sides of every flag.
    flags = {rid for line in (OUT/"A-pairs.jsonl").read_text().splitlines()
             for rid in json.loads(line)[:2]}
    pool = rows("A")
    if len(pool) != 5278:
        raise ValueError("Incomplete A")
    rng = random.Random(20261230)
    rng.shuffle(pool)
    output = []
    for split, dates, sizes in [
            ("train", ["2024:06:07", "2024:06:08"], [220, 185, 55, 55, 55, 55]),
            ("val", ["2024:04:26"], [80, 65, 20, 20, 20, 20])]:
        for (label, idx), limit in zip(A.items(), sizes, strict=True):
            batch = [dict(r, target=LABELS[idx], split=split, group="A-"+r["time"][:10])
                     for r in pool if r["label"] == label and r["time"][:10] in dates
                     and r["id"] not in flags and "error" not in r]
            output.extend(batch[:limit])
    return output


def sheets(panel, tag, side=96, columns=10):
    (OUT / f"{tag}-review.json").write_text(json.dumps(panel))
    print(Counter((r["split"],r["label"]) for r in panel))
    for start in range(0, len(panel), 100):
        canvas = Image.new("RGB", (columns*side, ((min(100,len(panel)-start)+columns-1)//columns)*(side+15)), "white")
        draw = ImageDraw.Draw(canvas)
        for i,r in enumerate(panel[start:start+100]):
            x,y = i%columns*side, i//columns*(side+15)
            with Image.open(r["path"]) as im:
                im.draft("RGB",(side*2,side*2))
                thumb = ImageOps.contain(ImageOps.exif_transpose(im).convert("RGB"),(side-1,side))
            canvas.paste(thumb,(x,y))
            draw.text((x,y+side),str(start+i)+" "+r["label"][:6],fill="black")
        canvas.save(OUT / f"{tag}{start//100}.jpg",quality=94)



# Fixed sheet positions before fitting. Exclude unclear marks, tiny subjects,
# mixed leaves, conspicuous hands and conflicting symptoms. This visual screen
# complements the source review and is not an independent agronomic diagnosis.
DROP_A = {
    1,4,6,7,13,14,15,16,17,18,22,23,28,31,32,34,37,38,39,43,48,53,57,71,
    83,86,87,90,92,96,101,107,109,112,114,115,117,118,125,130,131,134,139,
    142,143,144,153,159,167,168,171,173,175,
    201,216,222,235,250,263,264,268,279,287,293,297,312,321,328,331,336,338,354,
    364,366,372,374,383,385,388,390,391,404,405,408,412,419,422,425,432,438,
    444,452,460,463,472,473,478,482,484,487,488,489,499,501,504,505,509,515,
    520,535,536,538,540,543,544,546,549,552,555,556,558,559,560,564,572,573,576,577,579,
    581,583,584,586,587,588,590,591,594,596,597,598,600,601,602,603,605,606,609,610,
    613,614,617,618,619,621,623,624,625,626,628,629,631,633,635,636,638,640,641,
    642,643,649,651,653,654,656,657,658,659,660,
    663,665,668,678,685,687,693,694,697,698,703,705,712,715,718,
    725,726,727,731,732,733,735,736,737,741,742,744,745,751,754,762,764,773,
    774,782,784,791,792,793,794,796,797,800,801,
}


def manifest(panel, drop, dest):
    import csv
    import hashlib
    columns = ["id","path","sha256","source_label","label","split","group"]
    accepted = [dict(r, source_label=r["label"], label=r["target"])
                for i, r in enumerate(panel) if i not in drop]
    with dest.open("w", newline="") as f:
        writer = csv.DictWriter(f, columns, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(accepted)
    print(hashlib.sha256(dest.read_bytes()).hexdigest(),
          Counter((r["split"],r["label"]) for r in accepted))


def prepare():
    manifest(shortlist(), DROP_A, OUT / "development.csv")


if __name__ == "__main__":
    sheets(shortlist(), "review")
    prepare()
