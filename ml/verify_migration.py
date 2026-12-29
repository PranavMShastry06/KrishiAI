"""Check private exports without writing weights, metrics or release bundles."""
import argparse
import json
from pathlib import Path

from delivery import digest, verify, verify_apk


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
    parser.add_argument("--assets", action="store_true")
    parser.add_argument("--apk", type=Path)
    args = parser.parse_args()
    assets(args.apk)
    if args.assets or args.apk:
        return

    import torch
    from ml.offline_panel import evaluate

    print("MPS available:", torch.backends.mps.is_available())
    for crop in ("maize", "rice", "soybean", "tea"):
        result = evaluate(crop)
        print(crop, "CPU decisions matched:", result["tested"])
    for manifest in sorted(Path("artifacts/release").glob("*/SHA256SUMS.txt")):
        if manifest.parent.name in {"KrishiAI", "KrishiAI-v0.1.0-demo.3"}:
            # Legacy releases predate the embedded inventory requirement.
            for line in manifest.read_text().splitlines():
                checksum, name = line.split(maxsplit=1)
                path = manifest.parent / name
                if not path.resolve().is_relative_to(manifest.parent.resolve()) or digest(path) != checksum:
                    raise ValueError(name)
            print("Legacy manifest matched:", manifest.parent)
        else:
            verify(manifest.parent)


if __name__ == "__main__":
    main()
