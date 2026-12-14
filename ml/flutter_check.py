"""Drive the Flutter gallery flow over HTTP with a real held-out maize image."""
import shutil
import subprocess
from pathlib import Path

from ml.verify_api import instance


def main():
    photo = Path("datasets/raw/maize/3myfctrgk3/Maize dataset/Fall_Armyworm/Fall_Armyworm_433.JPG")
    if not photo.is_file():
        raise FileNotFoundError(photo)
    with instance() as url:
        subprocess.run([shutil.which("flutter"), "test", "--no-pub", "test/live_test.dart",
                        "--dart-define=KRISHI_URL=" + url,
                        "--dart-define=KRISHI_PHOTO=" + photo.resolve().as_posix()],
                       cwd="mobile", check=True, timeout=300)


if __name__ == "__main__":
    main()
