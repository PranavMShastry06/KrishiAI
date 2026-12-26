import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi import HTTPException, UploadFile
from PIL import Image
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from backend.app.core.database import Base
from backend.app.routes import history, scan
from backend.app.services import image_service, prediction


class RouteTests(unittest.IsolatedAsyncioTestCase):
    async def test_upload_and_history(self):
        engine = create_engine("sqlite://")
        Base.metadata.create_all(engine)
        with TemporaryDirectory() as tmp, Session(engine) as db, \
                patch.object(image_service, "UPLOAD_DIR", Path(tmp)), \
                patch.object(scan, "UPLOAD_DIR", Path(tmp)), \
                patch.dict(prediction.MODELS, clear=True):
            for crop in scan.SUPPORTED_CROPS:
                buf = BytesIO()
                Image.new("RGB", (32, 32)).save(buf, "PNG")
                buf.seek(0)
                result = await scan.scan_crop(UploadFile(buf), crop, "Kannada", db)
                self.assertEqual(result["status"], "unsupported")
                self.assertIsNone(result["pest"])
                record = history.get_scan(result["scan_id"], db)
                self.assertTrue((Path(tmp) / record.image_path).exists())
                with self.assertRaises(HTTPException):
                    history.explanation(record.id, db)
            self.assertEqual(len(history.get_history(db)), 4)
            with self.assertRaises(HTTPException):
                await scan.scan_crop(UploadFile(BytesIO(b"bad")), "rice", "Hindi", db)
            photo = Path(tmp) / record.image_path
            overlay = photo.with_suffix(".cam.jpg")
            overlay.touch()
            history.delete_scan(record.id, db)
            self.assertFalse(photo.exists())
            self.assertFalse(overlay.exists())
            self.assertEqual(len(history.get_history(db)), 3)

    def test_delete_preserves_shared_and_unmanaged_files(self):
        engine = create_engine("sqlite://")
        Base.metadata.create_all(engine)
        with TemporaryDirectory() as tmp, Session(engine) as db, patch.object(
                image_service, "UPLOAD_DIR", Path(tmp)):
            shared = "a" * 32 + ".jpg"
            for name in (shared, "notes.jpg"):
                (Path(tmp) / name).touch()
            for name in (shared, shared, "notes.jpg"):
                db.add(history.Scan(crop="rice", image_path=name))
            db.commit()
            history.delete_scan(1, db)
            history.delete_scan(3, db)
            self.assertTrue((Path(tmp) / shared).exists())
            self.assertTrue((Path(tmp) / "notes.jpg").exists())

    async def test_failed_inference_removes_generated_files(self):
        def fail(path, crop):
            path.with_suffix(".cam.jpg").touch()
            raise RuntimeError("internal diagnostic")

        with TemporaryDirectory() as tmp, Session() as db, \
                patch.object(image_service, "UPLOAD_DIR", Path(tmp)), \
                patch.object(scan, "UPLOAD_DIR", Path(tmp)), \
                patch.object(scan, "predict_image", fail):
            buf = BytesIO()
            Image.new("RGB", (80, 80)).save(buf, "PNG")
            with self.assertRaises(HTTPException) as caught:
                await scan.scan_crop(UploadFile(BytesIO(buf.getvalue())), "rice", "Hindi", db)
            self.assertEqual(caught.exception.status_code, 500)
            self.assertNotIn("diagnostic", caught.exception.detail)
            self.assertFalse(list(Path(tmp).iterdir()))

    async def test_rejected_uploads(self):
        with Session() as db, patch.object(scan, "MAX_FILE_SIZE", 128):
            for data, lang, status in [(b"bad", "Hindi", 400), (bytes(129), "Hindi", 413),
                                       (b"bad", "unknown", 400)]:
                with self.assertRaises(HTTPException) as caught:
                    await scan.scan_crop(UploadFile(BytesIO(data)), "rice", lang, db)
                self.assertEqual(caught.exception.status_code, status)
