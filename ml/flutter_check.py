"""Exercise real API and Flutter transport with local demo fixtures."""
import argparse
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image
import requests

from ml.verify_api import instance
from ml.pilot import reviewed


def main():
    photo = Path("datasets/raw/maize/3myfctrgk3/Maize dataset/Fall_Armyworm/Fall_Armyworm_433.JPG")
    if not photo.is_file():
        raise FileNotFoundError(photo)
    parser = argparse.ArgumentParser()
    parser.add_argument("--wifi", action="store_true")
    args = parser.parse_args()
    with instance(wifi=args.wifi) as url, TemporaryDirectory() as folder:
        print("Testing", url, requests.get(url + "/health", timeout=15).json(), flush=True)
        root = Path(folder)
        Image.new("RGB", (256, 256)).save(root / "blank.jpg")
        (root / "invalid.jpg").write_bytes(b"invalid")
        # Select positive smoke fixtures only. ml.verify_api measures the full panel.
        for crop, name, label in (("rice", "rice", "dead_heart"),
                                  ("soybean", "soybean_fresh", "chewing")):
            for row in reviewed(Path("ml") / (name + ".csv")):
                if row["split"] != "test" or row["label"] != label:
                    continue
                target = root / (crop + ".jpg")
                with Image.open(row["path"]) as image:
                    image.thumbnail((1600, 1600))
                    image.save(target, quality=92)
                reply = requests.post(url + "/scan/", files={"image": target.read_bytes()},
                                      data={"crop": crop}, timeout=60)
                reply.raise_for_status()
                if reply.json()["damage_type"] == label:
                    break
            else:
                raise AssertionError("No accepted fixture for " + crop)
        subprocess.run([shutil.which("flutter"), "test", "--no-pub", "test/live_test.dart",
                        "--dart-define=KRISHI_URL=" + url,
                        "--dart-define=KRISHI_FIXTURES=" + root.as_posix(),
                        "--dart-define=KRISHI_PHOTO=" + photo.resolve().as_posix()],
                       cwd="mobile", check=True, timeout=480)


if __name__ == "__main__":
    main()
