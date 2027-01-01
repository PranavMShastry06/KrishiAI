"""Check private exports without writing weights, metrics or release bundles."""
import argparse
import json
from pathlib import Path

from delivery import digest, verify, verify_apk, verify_manifest


def assets(apk=None):
    hashes = json.loads(Path("docs/metrics/mobile-assets.json").read_text())
    expected = {f"{crop}.{ext}" for crop in ("maize", "rice", "soybean", "tea")
                for ext in ("json", "onnx")}
    root = Path("artifacts/mobile")
    if set(hashes) != expected or {p.name for p in root.iterdir()} != expected:
        raise ValueError("Unexpected mobile inventory")
    for name, checksum in hashes.items():
        path = root / name
        if path.is_symlink() or digest(path) != checksum:
            raise ValueError(name)
    if apk:
        verify_apk(apk, hashes)
    print("Verified eight mobile assets", apk or root)


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--assets", action="store_true")
    mode.add_argument("--apk", type=Path)
    mode.add_argument("--releases", type=Path, metavar="DIRECTORY",
                      help="Check release folders without loading models")
    args = parser.parse_args()
    if args.releases is not None:
        verify_releases(args.releases)
        return
    assets(args.apk)
    if args.assets or args.apk:
        return

    import torch
    from ml.offline_panel import evaluate

    print("MPS available:", torch.backends.mps.is_available())
    for crop in ("maize", "rice", "soybean", "tea"):
        result = evaluate(crop)
        print(crop, "CPU decisions matched:", result["tested"])
    verify_releases(Path("artifacts/release"))


def verify_releases(root: Path):
    """Audit historical demo bundles independently of model evaluation."""
    manifests = sorted([*root.glob("*/SHA256SUMS.txt"), *root.glob("CropSentry-*/SHA256SUMS")])
    if not manifests:
        raise ValueError("No release manifests found")
    for manifest in manifests:
        if manifest.parent.name.startswith("CropSentry-"):
            files = verify_manifest(manifest)
            field = manifest.parent / "CropSentry-Field.apk"
            original = manifest.parent / "CropSentry.apk"
            if field not in files:
                raise ValueError("Missing CropSentry Field checksum")
            if original.exists() and original not in files:
                raise ValueError("Missing companion APK checksum")
            print("Field manifest matched:", manifest.parent)
        elif manifest.parent.name in {"KrishiAI", "KrishiAI-v0.1.0-demo.3"}:
            # Legacy releases predate the embedded inventory requirement.
            verify_manifest(manifest)
            print("Legacy manifest matched:", manifest.parent)
        else:
            verify(manifest.parent)


if __name__ == "__main__":
    main()
