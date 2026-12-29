"""Build an attributed demo from fixed test rows. Run from the repository root."""
import argparse
import csv
import hashlib
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageOps
import requests

from ml.pilot import reviewed
from ml.secondary import approved_run
from ml.verify_api import instance

LICENSE = "https://creativecommons.org/licenses/by/4.0/"
DATA = "https://data.mendeley.com/datasets/"
SOURCES = {
    "tea": ("Megha Gupta, CS-D Assam (Project-AgML mirror)", DATA + "94fzcdz8gz/1"),
    "maize": ("Faruk Ahmed, MLD", DATA + "3myfctrgk3/1"),
    "rice": ("Chonchal Khan and Md Assaduzzaman", DATA + "hnfjs42d5g/1"),
    "rice_control": ("Sadia Afrin Rimi and Md Jalal Uddin Chowdhury, RiceLeafBD",
                     DATA + "kx9rx8p2mz/1"),
    "soybean": ("Shinde and Attar, MH-SoyaHealthVision (AgML leaf mirror)",
                DATA + "hkbgh5s3b7/1"),
}
MAIZE = "704b02195ffc68d0db9c5a10f59d3abca965ed1fafbee559bf69b1a9aa05f320"


def selection():
    """Select by source folder and test digest alone, before model startup."""
    selected, excluded, versions = [], set(), {}
    for name in ("maize", "rice", "soybean", "soybean_fresh"):
        manifest = Path("ml") / (name + ".csv")
        if name == "maize":
            if hashlib.sha256(manifest.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != MAIZE:
                raise ValueError("Changed maize panel")
            version = MAIZE[:12]
        else:
            version = approved_run(manifest)
        rows = reviewed(manifest)  # checks actual bytes, duplicates and group isolation
        excluded.update(row["sha256"] for row in rows if row["split"] != "test")
        if name == "soybean":
            continue  # Earlier training and validation exclusions also apply.
        crop = name.removesuffix("_fresh")
        versions[crop] = version + ("-temperature-v1" if crop == "soybean" else "")
        folders = {}
        for row in rows:
            if row["split"] == "test":
                folders.setdefault(Path(row["path"]).parent.name, []).append(row)
        for folder, candidates in sorted(folders.items()):
            if len(candidates) < 2:
                raise ValueError(f"Insufficient examples in {folder}")
            for i, row in enumerate(sorted(candidates, key=lambda r: r["sha256"])[:2], 1):
                source = crop
                if crop == "rice" and folder in {"healthy_control", "blight", "spot"}:
                    source = "rice_control"
                selected.append((crop, f"{crop}-{folder.lower()}-{i}.jpg", source, row))
    from ml.pilot import crop_panel
    from ml.tea_mixed import DEV
    versions["tea"] = DEV[:12] + "-mixed"
    rows = crop_panel("tea")
    excluded.update(r["sha256"] for r in rows if r["split"] != "test")
    for label in sorted({r["source_label"] for r in rows if r["split"]=="test"}):
        options = [r for r in rows if r["source_label"]==label and r["split"]=="test"]
        for i,row in enumerate(sorted(options,key=lambda r:r["sha256"])[:2],1):
            selected.append(("tea",f"tea-{label.lower()}-{i}.jpg","tea",row))
    chosen = {row["sha256"] for _, _, _, row in selected}
    if len(chosen) != len(selected) or chosen & excluded or len(selected) != 38:
        raise ValueError("Test selection changed or overlaps a training/validation file")
    return selected, versions, excluded


def prepare(path):
    # Match the large-photo simulation in ml.verify_api and omit source metadata.
    with Image.open(path) as source:
        source.draft("RGB", (1600, 1600))
        photo = ImageOps.exif_transpose(source)
        photo.thumbnail((1600, 1600))
        output = BytesIO()
        photo.convert("RGB").save(output, "JPEG", quality=92)
        return output.getvalue()


def scan(client, url, crop, image):
    reply = client.post(url + "/scan/", files={"image": (image.name, image.read_bytes(), "image/jpeg")},
                        data={"crop": crop}, timeout=60)
    reply.raise_for_status()
    result = reply.json()
    cam = False
    if result["status"] == "completed":
        overlay = client.get(f"{url}/history/{result['scan_id']}/explanation", timeout=30)
        if overlay.status_code == 200:
            with Image.open(BytesIO(overlay.content)) as decoded:
                decoded.load()
            cam = True
    return {**{key: result[key] for key in ("status", "damage_type", "pest", "confidence")},
            "overlay_decoded": cam}


def build(root):
    chosen, versions, excluded = selection()
    images = root / "images"
    images.mkdir()
    cases = []
    for crop, name, key, row in chosen:
        author, link = SOURCES[key]
        data = prepare(row["path"])
        digest = hashlib.sha256(data).hexdigest()
        if digest in excluded:
            raise ValueError("Transformed file overlaps a training or validation original")
        (images / name).write_bytes(data)
        cases.append(dict(file=name, crop=crop, expected=row["label"], source=row["path"],
                          credit=author, url=link, licence=LICENSE, original_sha256=row["sha256"],
                          exported_sha256=digest, group=row["group"]))
    blank = images / "blank.jpg"
    Image.new("RGB", (256, 256), "gray").save(blank)
    for crop, expected in (("maize", "uncertain"), ("tea", "uncertain")):
        cases.append(dict(file=blank.name, crop=crop, expected=expected, source="Generated flat gray",
                          credit="Krishi AI technical control", url="", licence="No external content",
                          original_sha256="", exported_sha256=hashlib.sha256(blank.read_bytes()).hexdigest(),
                          group="synthetic"))
    with instance() as url, requests.Session() as client:
        response = client.get(url + "/models", timeout=30)
        response.raise_for_status()
        models = response.json()
        for crop, version in versions.items():
            if models[crop].get("version") != version:
                raise ValueError(f"Install reviewed {crop} weights before the replay")
        for case in cases:
            crop = case["crop"]
            case["version"] = models[crop].get("version")
            case.update(scan(client, url, crop, images / case["file"]))
            actual = case["damage_type"] or case["status"]
            case["match"] = actual == case["expected"]
            print(crop, case["file"], case["expected"], actual, flush=True)
    with (root / "index.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=cases[0].keys())
        writer.writeheader()
        writer.writerows(cases)
    with (root / "README.md").open("w", encoding="utf-8") as stream:
        stream.write("""# Krishi AI sample gallery

Copy images/ to the phone and keep index.csv with the files for attribution.
Use the crop column, including the two different checks using blank.jpg.
The 38 photos are JPEG derivatives (orientation applied, longest edge capped
at 1600 pixels, quality 92). Each is licensed under CC BY 4.0
(https://creativecommons.org/licenses/by/4.0/). Source credits, URLs, licence,
hashes and raw model outputs are in index.csv. Soybean mirror:
https://huggingface.co/datasets/Project-AgML/MH_SoyaHealthVision_disease_classification_leaf

These test files were excluded from fitting and validation. They have been
evaluated previously. Field independence is unknown. Scores are experimental.
The table records actual uploads to a temporary local server. Phone compression
may alter borderline results. A dash means the server supplied no value.

| Crop | File | Expected | Returned | Possible pest | Score |
|---|---|---|---|---|---:|
""")
        for c in cases:
            score = "-" if c["confidence"] is None else f"{c['confidence']:.3f}"
            stream.write(f"| {c['crop']} | [{c['file']}](images/{c['file']}) | {c['expected']} | "
                         f"{c['damage_type'] or c['status']} | {c['pest'] or '-'} | {score} |\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", default="demo7-samples", help="New folder name under artifacts")
    name = parser.parse_args().folder
    if not name or Path(name).name != name or name in {".", ".."}:
        parser.error("Supply a new folder name only")
    target = Path("artifacts") / name
    if target.exists():
        parser.error(f"Preserving {target}. Use --folder with another name.")
    with TemporaryDirectory(dir=target.parent) as tmp:
        staging = Path(tmp) / "panel"
        staging.mkdir()
        build(staging)
        staging.rename(target)
    print(target.resolve())


if __name__ == "__main__":
    main()
