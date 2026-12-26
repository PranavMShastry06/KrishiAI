"""Verify a private demo bundle. Device operations require the explicit deploy subcommand."""
from pathlib import Path
import hashlib
import os
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
VERSION = "KrishiAI-v0.1.0-demo.4"
PACKAGE = "in.krishi.krishi_ai"
SDK = Path(os.getenv("ANDROID_HOME") or os.getenv("ANDROID_SDK_ROOT") or r"C:\Android\Sdk")


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(folder: Path) -> Path:
    """Check every manifest entry, including the APK, before reading any device state."""
    apk = folder / "android/KrishiAI-debug.apk"
    seen = set()
    for line in (folder / "SHA256SUMS.txt").read_text(encoding="utf8").splitlines():
        expected, name = line.split(maxsplit=1)
        path = folder / name
        if not path.resolve().is_relative_to(folder.resolve()) or digest(path) != expected:
            raise ValueError(f"Integrity failure: {name}")
        seen.add(path)
    if apk not in seen:
        raise ValueError("Missing APK checksum")
    with zipfile.ZipFile(apk) as archive:
        if archive.testzip():
            raise ValueError("Damaged APK")
        for crop in ("maize", "rice", "soybean"):
            for ext in ("onnx", "json"):
                archive.getinfo(f"assets/{crop}.{ext}")
    print("Verified files:", len(seen), "APK:", apk)
    return apk


def serial_from(output: str) -> str:
    devices = [line.split() for line in output.splitlines()
               if line.strip() and not line.startswith(("List of devices", "*"))]
    if len(devices) != 1 or devices[0][1:2] != ["device"]:
        raise ValueError("Connect one unlocked phone, authorize USB debugging and retry.")
    return devices[0][0]


def deploy(apk: Path) -> None:
    """Install only the checked APK. Never uninstall or clear an existing package."""
    adb = shutil.which("adb") or str(SDK/"platform-tools/adb.exe")
    serial = serial_from(subprocess.check_output([adb, "devices"], text=True, timeout=20))

    def run(*args):
        return subprocess.check_output([adb, "-s", serial, *args], text=True, timeout=240)

    if "Success" not in run("install", "-r", str(apk)):
        raise RuntimeError("Install failed. Check signing key and Android version.")
    print("Installed with data preservation.")
    try:
        run("reverse", "tcp:8000", "tcp:8000")
        print("Optional backend forwarding configured.")
    except subprocess.SubprocessError:
        print("USB forwarding unavailable. Use on-device mode.")
    status = run("shell", "am", "start", "-W", "-n", PACKAGE + "/.MainActivity")
    print(status)
    if "Status: ok" not in status or not run("shell", "pidof", PACKAGE).strip():
        raise RuntimeError("Launch could not be confirmed.")


if __name__ == "__main__":
    try:
        if sys.argv[1:] not in (["verify"], ["deploy"]):
            raise ValueError("Use verify or deploy")
        bundle = ROOT if (ROOT/"SHA256SUMS.txt").exists() else ROOT/"artifacts/release"/VERSION
        verified = verify(bundle)
        if sys.argv[1] == "deploy":
            deploy(verified)
    except (OSError, ValueError, RuntimeError, KeyError, zipfile.BadZipFile, subprocess.SubprocessError) as error:
        sys.exit(f"{error} Check package files, Platform-Tools and signing. Preserve existing data.")
