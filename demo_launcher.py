"""Local demo launcher. Never kill a process by port, name or PID."""
import importlib.metadata as packages
import json
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.request

ROOT = Path(__file__).resolve().parent
ART = ROOT / "artifacts"
ACTIVE = ART / "launcher.id"
HOST, PORT = "127.0.0.1", 8000
CROPS = ("rice", "maize", "soybean", "wheat")


def missing():
    result = []
    for line in (ROOT / "requirements.txt").read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, expected = line.split("==")
        if sys.platform == "darwin":
            expected = expected.removesuffix("+cpu")
        try:
            if packages.version(name) == expected:
                continue
        except packages.PackageNotFoundError:
            pass
        result.append(line)
    return result


def check(install=False):
    if sys.version_info[:2] != (3, 11) or sys.maxsize < 2**32:
        raise RuntimeError("Use 64-bit Python 3.11.")
    required = missing()
    if install and sys.platform != "darwin":
        pip = [sys.executable, "-m", "pip", "--disable-pip-version-check"]
        cpu = [line for line in required if line.endswith("+cpu")]
        if cpu:
            subprocess.run(pip + ["install", "--index-url", "https://download.pytorch.org/whl/cpu",
                                  *cpu], check=True)
        if required:
            subprocess.run(pip + ["install", "-r", "requirements.txt"], check=True)
        subprocess.run(pip + ["check"], check=True)
        required = missing()
    if required:
        raise RuntimeError("Run the platform setup script to restore " + ", ".join(required))
    print("Python dependency versions verified.")
    found = [c for c in CROPS if (ART / f"{c}.pt").is_file()]
    print("Checkpoint files found:", ", ".join(found) or "none")
    if not found:
        print("Restore trusted local checkpoints in artifacts before starting. See docs/demo.md.")
    return found


def android():
    print("Android: enable USB debugging, connect one trusted phone and approve its fingerprint.")
    print("Run adb reverse tcp:8000 tcp:8000 after reconnecting. Keep the app at http://127.0.0.1:8000.")
    candidates = [shutil.which("adb"), r"C:\Android\Sdk\platform-tools\adb.exe",
                  Path.home() / "AppData/Local/Android/Sdk/platform-tools/adb.exe"]
    adb = next((str(p) for p in candidates if p and Path(p).is_file()), None)
    if not adb:
        print("ADB missing. Install Android SDK Platform-Tools for USB access.")
        return
    try:
        def command(*args):
            return subprocess.check_output([adb, *args], timeout=12, text=True).strip()
        devices = [row.split()[0] for row in command("devices").splitlines()
                   if len(row.split()) == 2 and row.split()[1] == "device"]
        if len(devices) != 1:
            print("Automatic USB forwarding skipped. Connect one authorized device and restart.")
            return
        target = ["-s", devices[0], "reverse"]
        routes = [row.split()[-2:] for row in command(*target, "--list").splitlines()]
        if ["tcp:8000", "tcp:8000"] not in routes:
            command(*target, "--no-rebind", "tcp:8000", "tcp:8000")
        print("USB forwarding configured. Open /health in the phone browser to confirm.")
    except (OSError, subprocess.SubprocessError) as exc:
        print("USB forwarding unavailable:", exc)


def stop():
    if not ACTIVE.exists():
        print("No demo started by this launcher.")
        return
    token = ACTIVE.read_text().strip()
    if len(token) != 32 or any(c not in "0123456789abcdef" for c in token):
        raise RuntimeError("Unrecognized launcher state. No process touched.")
    signal = ART / f"stop-{token}.tmp"
    signal.touch()
    try:
        for _ in range(300):
            if not ACTIVE.exists() or ACTIVE.read_text().strip() != token:
                print("Krishi AI demo stopped.")
                return
            time.sleep(.1)
        raise RuntimeError("No shutdown acknowledgement. Check the launcher window.")
    finally:
        signal.unlink(missing_ok=True)


def start():
    found = check()
    if not found:
        raise RuntimeError("No model available for inference.")
    import uvicorn
    with socket.socket() as sock:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        try:
            sock.bind((HOST, PORT))
        except OSError as error:
            raise RuntimeError("Port 8000 is already occupied. Existing services left intact.") from error
        server = uvicorn.Server(uvicorn.Config("backend.app.main:app", host=HOST, port=PORT,
                                               log_level="warning", access_log=False))
        worker = threading.Thread(target=server.run, kwargs={"sockets": [sock]})
        token = secrets.token_hex(16)
        signal = ART / f"stop-{token}.tmp"
        ACTIVE.write_text(token)
        print("Loading CPU models. Keep this window open. Use the platform stop script or Ctrl+C to finish.")
        worker.start()
        try:
            while not server.started and worker.is_alive():
                if signal.exists():
                    return
                time.sleep(.2)
            if not server.started:
                raise RuntimeError("API startup failed.")
            url = f"http://{HOST}:{PORT}"
            client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with client.open(url + "/health", timeout=15) as response:
                health = json.load(response)
            if health["status"] != "healthy" or not health["loaded_crops"]:
                raise RuntimeError("No usable checkpoint passed validation.")
            print("Health verified:", url + "/health")
            print("Backend URL:", url)
            for crop in CROPS:
                print(crop, "experimental" if crop in health["loaded_crops"] else "unavailable")
            try:
                addresses = sorted(set(socket.gethostbyname_ex(socket.gethostname())[2]))
                print("PC IPv4 (reference only, LAN access disabled):", ", ".join(addresses))
            except OSError:
                print("PC address unavailable. USB uses loopback.")
            if os.name == "nt":
                android()
            while worker.is_alive() and not signal.exists():
                time.sleep(.25)
            if not worker.is_alive():
                raise RuntimeError("Server exited unexpectedly.")
        except KeyboardInterrupt:
            pass
        finally:
            server.should_exit = True
            worker.join()
            if ACTIVE.exists() and ACTIVE.read_text() == token:
                ACTIVE.unlink()


if __name__ == "__main__":
    try:
        {"setup": lambda: check(True), "start": start, "stop": stop}[sys.argv[1]]()
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        sys.exit(str(exc))
