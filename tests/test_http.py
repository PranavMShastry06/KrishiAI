"""Exercise multipart HTTP against an isolated loopback server."""
from io import BytesIO
from pathlib import Path
import socket
from tempfile import TemporaryDirectory
from threading import Thread
import time
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from PIL import Image
import requests
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import uvicorn

from backend.app.core.database import Base, get_db
from backend.app.routes import history, scan
from backend.app.services import image_service, prediction


class HttpTests(unittest.TestCase):
    def test_roundtrip(self):
        app = FastAPI()
        app.include_router(scan.router)
        app.include_router(history.router)
        with TemporaryDirectory() as tmp, socket.socket() as sock, \
                patch.object(scan, "UPLOAD_DIR", Path(tmp)), \
                patch.object(image_service, "UPLOAD_DIR", Path(tmp)), \
                patch.dict(prediction.MODELS, clear=True):
            engine = create_engine("sqlite:///" + (Path(tmp) / "test.db").as_posix())
            Base.metadata.create_all(engine)
            sessions = sessionmaker(engine)

            def isolated():
                with sessions() as db:
                    yield db

            app.dependency_overrides[get_db] = isolated
            sock.bind(("127.0.0.1", 0))
            url = "http://127.0.0.1:%s" % sock.getsockname()[1]
            server = uvicorn.Server(uvicorn.Config(app, log_level="error"))
            worker = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
            worker.start()
            try:
                for _ in range(200):
                    if server.started:
                        break
                    time.sleep(.025)
                self.assertTrue(server.started)
                photo = BytesIO()
                Image.new("RGB", (40, 60)).save(photo, "JPEG")
                files = {"image": ("photo.jpg", photo.getvalue(), "image/jpeg")}
                for crop in scan.SUPPORTED_CROPS:
                    response = requests.post(url + "/scan/", files=files, timeout=8,
                                             data={"crop": crop, "language": "Malayalam"})
                    self.assertEqual(response.status_code, 200)
                    data = response.json()
                    self.assertEqual(data["status"], "unsupported")
                    self.assertIsNone(data["confidence"])
                    record = requests.get(url + "/history/" + str(data["scan_id"]), timeout=8)
                    self.assertEqual(record.json()["crop"], crop)
                self.assertEqual(len(requests.get(url + "/history/", timeout=8).json()), 4)
                bad = requests.post(url + "/scan/", files=files, data={"crop": "other"}, timeout=8)
                self.assertEqual(bad.status_code, 400)
            finally:
                server.should_exit = True
                worker.join(timeout=8)
                engine.dispose()
            with sessions() as reopened:
                self.assertEqual(reopened.query(history.Scan).count(), 4)
            engine.dispose()
