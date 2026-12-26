"""Build a local submission folder from reviewed files only. Run after APK verification."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts"
APK = ROOT / "mobile/build/app/outputs/flutter-apk/app-debug.apk"


def digest(path, algorithm="sha256"):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, algorithm).hexdigest()


def require(valid, reason):
    if not valid:
        raise ValueError(reason)


def assemble(folder):
    def put(source, name):
        path = folder / name
        path.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(source, path)

    require(digest(APK, "sha1") == Path(str(APK) + ".sha1").read_text().strip(), "APK digest")
    with zipfile.ZipFile(APK) as archive:
        require(archive.testzip() is None, "Invalid APK")
        require(not any(n.endswith((".pt", ".pth", ".db", ".env")) for n in archive.namelist()),
                "Unexpected private APK content")
    put(APK, "android/KrishiAI-debug.apk")
    for name in ("setup.bat", "start.bat", "stop.bat", "demo_launcher.py", "demo_wifi.py", "requirements.txt",
                 "ml/model.py", "docs/START-HERE.txt"):
        put(ROOT / name, Path(name).name if name.startswith("docs/") else name)
    tracked = subprocess.check_output(["git", "ls-files", "docs", "backend/app"], cwd=ROOT,
                                      text=True).splitlines()
    for name in tracked:
        if name in {"docs/MASTER_PLAN.md", "docs/EXECUTION_TRACKER.md"}:
            continue
        if ((name.startswith("docs/") and name.endswith((".md", ".html", ".json")))
                or (name.startswith("backend/app/") and name.endswith(".py"))):
            put(ROOT / name, name)
    for name in ("presentation.html", "rehearsal.md", "diagrams.md", "submission.md",
                 "demo-samples.md", "verification.md"):
        require((folder / "docs" / name).is_file(), name)
    pdf = OUT / "presentation.pdf"
    require(pdf.read_bytes().startswith(b"%PDF-"), "Presentation PDF")
    put(pdf, "docs/presentation.pdf")
    diagrams = OUT / "diagrams.html"
    content = diagrams.read_text(encoding="utf8")
    require(content.count("<svg") == 4 and "<script" not in content, "Diagram export")
    put(diagrams, "docs/diagrams.html")
    samples = OUT / "demo-samples"
    for name in ("README.md", "index.csv"):
        put(samples / name, "samples/" + name)
    with (samples / "index.csv").open(encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == 28 and len({r["file"] for r in rows}) == 27, "Incomplete gallery")
    for row in rows:
        name = row["file"]
        require(Path(name).name == name and name.endswith(".jpg"), "Unexpected gallery name")
        photo = samples / "images" / name
        require(digest(photo) == row["exported_sha256"], name)
        put(photo, "samples/images/" + name)
    results = json.loads((OUT / "http.json").read_text())
    pinned = json.loads((ROOT / "docs/metrics/http.json").read_text())
    for crop, metrics in pinned.items():
        for key, expected in metrics.items():
            if key != "median_http_ms":
                require(results[crop][key] == expected, f"Changed {crop} {key}. Review metrics first.")
    put(OUT / "http.json", "docs/metrics/final-replay.json")
    with (folder / "models.txt").open("w", encoding="utf8") as report:
        print("Experimental deployments verified on the demo laptop. Weights stay private.", file=report)
        for crop, data in results.items():
            name = crop + ".pt"
            print(name, data["version"], "SHA256", digest(OUT / name), file=report)
        print("Wheat unavailable. No eligible training panel.", file=report)
    with (folder / "SHA256SUMS.txt").open("w", encoding="utf8") as manifest:
        for path in sorted(folder.rglob("*")):
            if path.is_file() and path.name != "SHA256SUMS.txt":
                print(digest(path), " ", path.relative_to(folder).as_posix(), sep="", file=manifest)


def main():
    destination = OUT / "release" / "KrishiAI-v0.1.0-demo.3"
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise FileExistsError(f"Preserving {destination}. Archive it before rebuilding.")
    with TemporaryDirectory(dir=destination.parent) as tmp:
        staging = Path(tmp) / "submission"
        staging.mkdir()
        assemble(staging)
        staging.rename(destination)
    print(destination)


if __name__ == "__main__":
    main()
