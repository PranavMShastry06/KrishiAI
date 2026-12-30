"""Build a local submission folder from reviewed files only. Run after APK verification."""
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import zipfile
from delivery import SDK, VERSION, verify

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts"
APK = ROOT / "mobile/build/app/outputs/flutter-apk/app-debug.apk"


def digest(path, algorithm="sha256"):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, algorithm).hexdigest()


def require(valid, reason):
    if not valid:
        raise ValueError(reason)


def validate_apk(apk, package):
    sdk = SDK / "build-tools/36.0.0"
    java = Path(os.getenv("JAVA_HOME", r"C:\Program Files\Android\Android Studio\jbr")) / "bin" / ("java.exe" if os.name == "nt" else "java")
    subprocess.run([str(java) if java.exists() else "java", "-jar", sdk/"lib/apksigner.jar",
                    "verify", "--verbose", apk], check=True)
    info = subprocess.check_output([sdk/("aapt.exe" if os.name == "nt" else "aapt"), "dump", "badging", apk],
                                   encoding="utf8",errors="replace")
    for marker in (f"package: name='{package}'", "versionCode='8'", "versionName='0.2.1'",
                   "launchable-activity: name='in.krishi.krishi_ai.MainActivity'",
                   "sdkVersion:'24'", "android.permission.INTERNET", "android.permission.RECORD_AUDIO",
                   "android.permission.ACCESS_FINE_LOCATION"):
        require(marker in info, marker)
    assets = json.loads((ROOT/"docs/metrics/mobile-assets.json").read_text())
    with zipfile.ZipFile(apk) as archive:
        for name, expected in assets.items():
            require(hashlib.sha256(archive.read("assets/"+name)).hexdigest() == expected, name)
        for abi in ("arm64-v8a", "armeabi-v7a", "x86_64"):
            for lib in ("onnxruntime", "onnxruntime4j_jni"):
                archive.getinfo(f"lib/{abi}/lib{lib}.so")
        require({p for p in archive.namelist() if p.endswith(".onnx")} ==
                {"assets/"+crop+".onnx" for crop in ("rice","maize","soybean","tea")}, "Graph inventory")
        require(archive.testzip() is None, "Invalid APK")
        require(not any(n.endswith((".pt", ".pth", ".db", ".env")) for n in archive.namelist()),
                "Unexpected private APK content")


def assemble(folder):
    def put(source, name):
        path = folder / name
        path.parent.mkdir(exist_ok=True, parents=True)
        shutil.copy(source, path)

    require(digest(APK, "sha1") == Path(str(APK) + ".sha1").read_text().strip(), "APK digest")
    sibling = OUT / "field/KrishiAI-Field.apk"
    validate_apk(APK, "in.krishi.krishi_ai")
    validate_apk(sibling, "in.krishi.krishi_ai.field")
    put(sibling, "android/KrishiAI-Field.apk")
    put(APK, "android/KrishiAI-debug.apk")
    for name in ("setup.bat", "start.bat", "stop.bat", "demo_launcher.py", "demo_wifi.py", "requirements.txt",
                 "mac_env.sh", "setup_mac.sh", "start_mac.sh", "stop_mac.sh",
                 "verify_mac.sh", "deploy_mac.sh", "delivery.py", "verify.bat", "deploy.bat", "ml/model.py", "ml/tea_photo.py", "docs/START-HERE.txt"):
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
    pdf = OUT / "demo10-slides.pdf"
    require(pdf.read_bytes().startswith(b"%PDF-"), "Presentation PDF")
    put(pdf, "docs/presentation.pdf")
    diagrams = OUT / "demo10-diagrams.html"
    content = diagrams.read_text(encoding="utf8")
    require(content.count("<svg") == 7 and "<script" not in content, "Diagram export")
    put(diagrams, "docs/diagrams.html")
    # Explicit allowlist. Never include handset captures or private replay data.
    for screen in ("before", "after", "signin", "registration", "crops", "camera",
                   "preview", "uncertain", "profile", "history", "dark"):
        image = OUT/"final"/(screen+".png")
        require(image.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), screen)
        put(image, "screenshots/"+image.name)
    put(ROOT/"mobile/assets/field/credits.txt", "screenshots/credits.txt")
    samples = OUT / "demo7-samples"
    for name in ("README.md", "index.csv"):
        put(samples / name, "samples/" + name)
    with (samples / "index.csv").open(encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == 40 and len({r["file"] for r in rows}) == 39, "Incomplete gallery")
    for row in rows:
        name = row["file"]
        require(Path(name).name == name and name.endswith(".jpg"), "Unexpected gallery name")
        photo = samples / "images" / name
        require(digest(photo) == row["exported_sha256"], name)
        put(photo, "samples/images/" + name)
    results = json.loads((OUT / "http.json").read_text())
    pinned = json.loads((ROOT / "docs/metrics/http.json").read_text())
    checkpoints = json.loads((ROOT / "docs/metrics/checkpoints.json").read_text())
    require(set(results) == set(pinned) == {"maize","rice","soybean","tea"}, "Incomplete HTTP replay")
    for crop, metrics in pinned.items():
        name = crop + ".pt"
        require(digest(OUT/name) == checkpoints[name], "Unreviewed checkpoint " + name)
        for key, expected in metrics.items():
            if key != "median_http_ms":
                require(results[crop][key] == expected, f"Changed {crop} {key}. Review metrics first.")
    require(all(row["version"] == results[row["crop"]]["version"] for row in rows),
            "Sample index has stale model versions")
    put(OUT / "http.json", "docs/metrics/final-replay.json")
    with (folder / "models.txt").open("w", encoding="utf8") as report:
        print("Private APK contains four ONNX graphs. Keep this bundle local. Server checkpoints separate.", file=report)
        for crop, data in results.items():
            name = crop + ".pt"
            print(name, data["version"], "SHA256", digest(OUT / name), file=report)
        print("Tea is for a single leaf on plain white paper. See docs/TEA.md.", file=report)
        print("Wheat unavailable. No eligible training panel.", file=report)
    with (folder / "SHA256SUMS.txt").open("w", encoding="utf8") as manifest:
        for path in sorted(folder.rglob("*")):
            if path.is_file() and path.name != "SHA256SUMS.txt":
                print(digest(path), "  ", path.relative_to(folder).as_posix(), sep="", file=manifest)


def main():
    destination = OUT / "release" / VERSION
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise FileExistsError(f"Preserving {destination}. Archive it before rebuilding.")
    with TemporaryDirectory(dir=destination.parent) as tmp:
        staging = Path(tmp) / "submission"
        staging.mkdir()
        assemble(staging)
        verify(staging, field=True)
        staging.rename(destination)
    print(destination)


if __name__ == "__main__":
    main()
