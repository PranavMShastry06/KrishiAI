"""Serve a temporary, private integration instance for HTTP and Flutter tests."""
from contextlib import contextmanager
from pathlib import Path
import socket
from tempfile import TemporaryDirectory
from threading import Thread
import time
from unittest.mock import patch

import torch
import uvicorn
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.core.database import Base, get_db
from backend.app import main
from backend.app.routes import scan
from backend.app.services import image_service


@contextmanager
def instance(port=0):
    torch.set_num_threads(2)
    with TemporaryDirectory() as tmp, socket.socket() as sock:
        root = Path(tmp)
        engine = create_engine("sqlite:///" + (root / "integration.db").as_posix())
        sessions = sessionmaker(engine)

        def isolated():
            with sessions() as db:
                yield db

        with patch.object(main, "engine", engine), patch.object(scan, "UPLOAD_DIR", root), \
                patch.object(image_service, "UPLOAD_DIR", root), \
                patch.dict(main.app.dependency_overrides, {get_db: isolated}):
            Base.metadata.create_all(engine)
            sock.bind(("127.0.0.1", port))
            server = uvicorn.Server(uvicorn.Config(main.app, log_level="error"))
            worker = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
            worker.start()
            try:
                for _ in range(1200):
                    if server.started or not worker.is_alive():
                        break
                    time.sleep(.05)
                if not server.started:
                    raise RuntimeError("API startup failed")
                yield "http://127.0.0.1:%s" % sock.getsockname()[1]
            finally:
                server.should_exit = True
                worker.join(timeout=30)
                engine.dispose()

def verify():
    import io
    import json
    import statistics
    from collections import Counter
    from PIL import Image
    import requests
    from ml.pilot import reviewed, BASE

    with instance() as url, requests.Session() as client:
        def read(path):
            response = client.get(url + path, timeout=60)
            response.raise_for_status()
            return response.json()

        def upload(data, crop):
            response = client.post(url + "/scan/", timeout=60,
                                   files={"image": ("sample.jpg", data, "image/jpeg")},
                                   data={"crop": crop, "language": "Kannada"})
            response.raise_for_status()
            return response.json()

        health = read("/health")
        print(health, flush=True)
        assert "maize" in health["loaded_crops"]
        stats = Counter()
        times = []
        for row in reviewed():
            if row["split"] != "test":
                continue
            data = Path(row["path"]).read_bytes()
            start = time.perf_counter()
            result = upload(data, "maize")
            times.append((time.perf_counter()-start)*1000)
            key = "/history/" + str(result["scan_id"])
            stored = read(key)
            for field in ["crop", "status", "damage_type", "pest", "confidence", "recommendation"]:
                assert stored[field] == result[field], field
            stats[result["status"]] += 1
            if result["status"] == "completed":
                if result["damage_type"] == row["label"]:
                    stats["correct"] += 1
                if result["pest"]:
                    stats["true_alert" if row["label"] == "chewing" else "false_alert"] += 1
                cam = client.get(url + key + "/explanation", timeout=30)
                if cam.ok:
                    with Image.open(io.BytesIO(cam.content)) as im:
                        im.verify()
                    stats["cam"] += 1
            else:
                assert result["pest"] is None
        assert len(read("/history/")) == 40
        assert stats["true_alert"] and stats["cam"]
        for crop in ("rice", "wheat", "soybean"):
            if crop not in health["loaded_crops"]:
                response = upload(data, crop)
                assert response["status"] == "unsupported" and response["pest"] is None
        blank = io.BytesIO()
        Image.new("RGB", (224,224)).save(blank, format="JPEG")
        rejected = upload(blank.getvalue(), "maize")
        assert rejected["status"] in ("unsupported","uncertain") and rejected["pest"] is None
        stats["median_http_ms"] = round(statistics.median(times), 2)
        print(stats)
        (BASE / "http.json").write_text(json.dumps(stats, indent=2))


if __name__ == "__main__":
    verify()
