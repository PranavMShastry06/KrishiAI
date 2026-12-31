"""Exercise image ingestion without accessing user uploads or history."""
import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi import HTTPException, UploadFile
from PIL import Image

from backend.app.routes import scan
from backend.app.services import image_service


class UploadTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(image_service, "UPLOAD_DIR", self.folder))
        self.enterContext(patch.object(scan, "UPLOAD_DIR", self.folder))

    def photo(self):
        data = BytesIO()
        Image.new("RGB", (40, 60)).save(data, "PNG")
        return data.getvalue()

    def test_multiple_frames(self):
        data = BytesIO()
        Image.new("RGB", (32, 32), "red").save(
            data, "PNG", save_all=True,
            append_images=[Image.new("RGB", (32, 32), "green")],
        )
        with self.assertRaises(ValueError):
            image_service.save_image(data.getvalue())
        self.assertEqual(list(self.folder.iterdir()), [])
