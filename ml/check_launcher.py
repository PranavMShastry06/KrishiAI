"""Opt-in integration check. Requires a free port and local demo weights."""
import json
import os
from pathlib import Path
import socket
import subprocess
import time
import urllib.request


def command(name):
    if os.name == "nt":
        return ["cmd.exe", "/d", "/c", name + ".bat"]
    return ["./" + name + "_mac.sh"]


def run(name):
    return subprocess.run(command(name), timeout=120, capture_output=True, text=True)


def main():
    os.environ["KRISHI_UNATTENDED"] = "1"
    state = Path("artifacts/launcher.id")
    if state.exists():
        raise RuntimeError("Stop your existing demo before this check.")
    with socket.socket() as other:
        other.bind(("127.0.0.1", 8000))
        other.listen()
        conflict = run("start")
        assert conflict.returncode and "already occupied" in conflict.stdout + conflict.stderr
        assert run("stop").returncode == 0
        with socket.create_connection(other.getsockname(), timeout=3):
            print("Unrelated listener survived start and stop checks.")
    child = subprocess.Popen(command("start"))
    try:
        for _ in range(1200):
            if child.poll() is not None:
                raise RuntimeError("Launcher exited before readiness.")
            if state.exists():
                try:
                    with urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=3) as response:
                        health = json.load(response)
                    break
                except OSError:
                    pass
            time.sleep(.25)
        else:
            raise RuntimeError("Server did not become ready.")
        assert health["status"] == "healthy"
        assert set(health["loaded_crops"]) == {"maize", "rice", "soybean", "tea"}
        print(health)
        time.sleep(2)
    finally:
        if state.exists() and child.poll() is None:
            result = run("stop")
            print(result.stdout, result.stderr)
            assert result.returncode == 0
    assert child.wait(30) == 0
    assert not state.exists()
    print("Lifecycle OK")


if __name__ == "__main__":
    main()
