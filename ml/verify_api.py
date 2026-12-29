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
def instance(port=0, wifi=False):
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
            from demo_wifi import DemoAccess, HOST
            host = HOST if wifi else "127.0.0.1"
            endpoint = DemoAccess(main.app) if wifi else main.app
            sock.bind((host, port))
            server = uvicorn.Server(uvicorn.Config(endpoint, log_level="error", proxy_headers=False))
            worker = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
            worker.start()
            try:
                for _ in range(1200):
                    if server.started or not worker.is_alive():
                        break
                    time.sleep(.05)
                if not server.started:
                    raise RuntimeError("API startup failed")
                yield f"http://{host}:{sock.getsockname()[1]}"
            finally:
                server.should_exit = True
                worker.join(timeout=30)
                engine.dispose()

def verify():
    import io
    import json
    import statistics
    from collections import Counter
    from PIL import Image, ImageOps
    import requests
    from ml.pilot import crop_panel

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
        assert "no-store" in client.get(url + "/history/", timeout=10).headers["Cache-Control"]
        print(health, flush=True)
        assert set(health["loaded_crops"]) == set(scan.SUPPORTED_CROPS)
        assert read("/crops")["supported_crops"] == [k.title() for k in scan.SUPPORTED_CROPS]
        models = read("/models")
        reports = {}
        blank = io.BytesIO()
        Image.new("RGB", (224, 224)).save(blank, format="JPEG")
        assert upload(blank.getvalue(), "wheat")["status"] == "unsupported"
        for crop in scan.SUPPORTED_CROPS:
            rejected = upload(blank.getvalue(), crop)
            assert rejected["pest"] is None
            if crop not in health["loaded_crops"]:
                assert rejected["status"] == "unsupported"
                continue
            assert rejected["status"] == "uncertain"

            before = len(read("/history/"))
            stats = Counter()
            times = []
            for row in crop_panel(crop):
                if row["split"] != "test":
                    continue
                data = Path(row["path"]).read_bytes()
                # Approximate the Android picker's 1600 px, quality 92 upload.
                # Some originals exceed the API's 20 MP limit.
                with Image.open(io.BytesIO(data)) as source:
                    if max(source.size) > 1600:
                        source.draft("RGB", (1600, 1600))
                        photo = ImageOps.exif_transpose(source)
                        photo.thumbnail((1600, 1600))
                        buf = io.BytesIO()
                        photo.convert("RGB").save(buf, "JPEG", quality=92)
                        data = buf.getvalue()
                        stats["resized"] += 1
                start = time.perf_counter()
                result = upload(data, crop)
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
                        stats["true_alert" if row["label"] not in ("healthy", "non_insect") else "false_alert"] += 1
                    cam = client.get(url + key + "/explanation", timeout=30)
                    if cam.ok:
                        with Image.open(io.BytesIO(cam.content)) as im:
                            im.verify()
                        stats["cam"] += 1
                else:
                    assert result["pest"] is None
            assert len(read("/history/")) == before + len(times)
            assert stats["true_alert"] and stats["cam"] and not stats["false_alert"]
            stats["median_http_ms"] = round(statistics.median(times), 2)
            reports[crop] = dict(stats, tested=len(times), version=models[crop]["version"])
            print(crop, reports[crop], flush=True)
        Path("artifacts/http.json").write_text(json.dumps(reports, indent=2))


if __name__ == "__main__":
    verify()
