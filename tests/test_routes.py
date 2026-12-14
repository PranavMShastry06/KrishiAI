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
            history.delete_scan(record.id, db)
            self.assertEqual(len(history.get_history(db)), 3)
