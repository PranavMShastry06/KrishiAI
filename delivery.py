"""Verify a private demo bundle. Device operations require the explicit deploy subcommand."""
from pathlib import Path, PureWindowsPath
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
VERSION = "KrishiAI-v0.2.1-demo.10"
PACKAGE = "in.krishi.krishi_ai"
SDK = Path(os.getenv("ANDROID_HOME") or os.getenv("ANDROID_SDK_ROOT") or
           (r"C:\Android\Sdk" if os.name == "nt" else Path.home()/"Library/Android/sdk"))


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_manifest(manifest: Path) -> set[Path]:
    """Verify a SHA-256 inventory without assuming a particular APK layout."""
    folder = manifest.parent
    if manifest.is_symlink() or not manifest.is_file():
        raise ValueError("Expected a regular checksum manifest")
    seen = set()
    for number, line in enumerate(manifest.read_text(encoding="utf-8-sig").splitlines(), 1):
        fields = line.split(maxsplit=1)
        if len(fields) != 2 or not re.fullmatch("[0-9a-fA-F]{64}", fields[0]):
            raise ValueError(f"Malformed checksum on line {number}")
        expected, name = fields
        if PureWindowsPath(name).anchor or ".." in PureWindowsPath(name).parts:
            raise ValueError(f"Non-relative path on line {number}")
        path = folder / name
        if path in seen:
            raise ValueError(f"Duplicate checksum on line {number}")
        # Check every component, including links that currently resolve inside the bundle.
        part = folder
        for component in path.relative_to(folder).parts:
            part = part / component
            if part.is_symlink():
                raise ValueError(f"Linked checksum entry on line {number}")
        if not path.is_file() or not path.resolve().is_relative_to(folder.resolve()):
            raise ValueError(f"Expected a regular bundle file on line {number}")
        if digest(path) != expected.lower():
            raise ValueError(f"Integrity failure: {name}")
        seen.add(path)
    if not seen:
        raise ValueError("Empty checksum manifest")
    return seen


def verify(folder: Path, *, field=False) -> Path:
    """Check every manifest entry, including the APK, before reading any device state."""
    apk = folder / "android/KrishiAI-debug.apk"
    seen = verify_manifest(folder / "SHA256SUMS.txt")
    if apk not in seen:
        raise ValueError("Missing APK checksum")
    metadata = folder / "docs/metrics/mobile-assets.json"
    if metadata not in seen:
        raise ValueError("Model inventory missing from manifest")
    approved = read_inventory(metadata)
    if folder.name == VERSION and "tea.onnx" not in approved:
        raise ValueError("Missing tea assets")
    verify_apk(apk, approved)
    sibling = folder / "android/KrishiAI-Field.apk"
    if sibling in seen:
        verify_apk(sibling, approved)
    elif field or sibling.exists() or folder.name == VERSION:
        raise ValueError("Missing Field APK checksum")
    if field:
        apk = sibling
    print("Verified files:", len(seen), "APK:", apk)
    return apk


def read_inventory(path: Path) -> dict[str, str]:
    def unique(pairs):
        values = dict(pairs)
        if len(values) != len(pairs):
            raise ValueError("Repeated model inventory key")
        return values

    data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(data, dict) or any(
            not isinstance(value, str) or not re.fullmatch("[a-f0-9]{64}", value)
            for value in data.values()):
        raise ValueError("Malformed model inventory")
    return data


def verify_apk(apk: Path, approved: dict) -> None:
    expected_names = {f"{crop}.{ext}" for crop in ("maize","rice","soybean")
                      for ext in ("onnx","json")}
    # Historical releases retain their original inventory.
    if "tea.onnx" in approved:
        expected_names.update({"tea.onnx", "tea.json"})
    if set(approved) != expected_names:
        raise ValueError("Unexpected model inventory")
    with zipfile.ZipFile(apk) as archive:
        names = archive.namelist()
        for asset in expected_names:
            if names.count("assets/" + asset) != 1:
                raise ValueError(f"Expected exactly one embedded asset: {asset}")
        if any(name.lower().endswith((".pt", ".pth", ".ckpt", ".safetensors"))
               for name in names):
            raise ValueError("Unexpected training checkpoint in APK")
        if archive.testzip():
            raise ValueError("Damaged APK")
        graphs = [name for name in archive.namelist() if name.endswith(".onnx")]
        if sorted(graphs) != sorted("assets/"+n for n in expected_names if n.endswith(".onnx")):
            raise ValueError("Unexpected embedded graph")
        for filename, expected in approved.items():
            with archive.open("assets/"+filename) as member:
                if hashlib.file_digest(member,"sha256").hexdigest() != expected:
                    raise ValueError("Changed model asset: "+filename)


def serial_from(output: str) -> str:
    devices = [line.split() for line in output.splitlines()
               if line.strip() and not line.startswith(("List of devices", "*"))]
    if len(devices) != 1 or devices[0][1:2] != ["device"]:
        raise ValueError("Connect one unlocked phone, authorize USB debugging and retry.")
    return devices[0][0]


def deploy(apk: Path, *, field=False) -> None:
    """Install only the checked APK. Never uninstall or clear an existing package."""
    adb = shutil.which("adb") or str(SDK/"platform-tools"/("adb.exe" if os.name == "nt" else "adb"))
    if not Path(adb).is_file():
        raise RuntimeError("Install Android SDK Platform-Tools or set ANDROID_SDK_ROOT before deployment.")
    serial = serial_from(subprocess.check_output([adb, "devices"], text=True, timeout=20))

    def run(*args):
        return subprocess.check_output([adb, "-s", serial, *args], text=True, timeout=240)

    try:
        outcome = run("install", "-r", str(apk))
    except subprocess.TimeoutExpired as error:
        # ADB can time out while Android is still finalizing the transaction.
        raise RuntimeError("Installation status unknown. Check the installed version "
                           "before retrying. Keep the existing app.") from error
    except subprocess.CalledProcessError as error:
        raise RuntimeError(f"Update failed. {(error.output or 'Install command failed').strip()} "
                           "Check signing identity and available storage. Keep the existing app.") from error
    lines = [line.strip() for line in outcome.splitlines() if line.strip()]
    if not lines or lines[-1] != "Success" or any(
            line.lower().startswith(("failure", "error:", "adb: failed")) for line in lines):
        raise RuntimeError(f"Update failed. {outcome.strip()} Check signing identity, free space and Android version. "
                           "Do not uninstall to resolve a signing conflict.")
    print("Installed with data preservation.")
    try:
        run("reverse", "--no-rebind", "tcp:8000", "tcp:8000")
        print("Optional backend forwarding configured.")
    except subprocess.SubprocessError:
        print("USB forwarding unavailable. Use on-device mode.")
    package = PACKAGE + ".field" if field else PACKAGE
    status = run("shell", "am", "start", "-W", "-n", package + "/" + PACKAGE + ".MainActivity")
    print(status)
    if "Status: ok" not in {line.strip() for line in status.splitlines()}:
        raise RuntimeError("Android did not confirm activity startup.")
    try:
        pids = run("shell", "pidof", package).split()
    except subprocess.SubprocessError as error:
        raise RuntimeError("Installed, but process verification failed.") from error
    if not pids or not all(re.fullmatch(r"[1-9][0-9]*", pid) for pid in pids):
        raise RuntimeError("Installed, but no valid app process was found.")


if __name__ == "__main__":
    try:
        if sys.argv[1:] not in (["verify"], ["deploy"], ["deploy-field"]):
            raise ValueError("Use verify, deploy or deploy-field")
        bundle = ROOT if (ROOT/"SHA256SUMS.txt").exists() else ROOT/"artifacts/release"/VERSION
        field = sys.argv[1] == "deploy-field"
        verified = verify(bundle, field=field)
        if sys.argv[1] != "verify":
            deploy(verified, field=field)
    except (OSError, ValueError, RuntimeError, KeyError, zipfile.BadZipFile, subprocess.SubprocessError) as error:
        sys.exit(f"{error} Check package files, Platform-Tools and signing. Preserve existing data.")
