"""Exercise image ingestion without accessing user uploads or history."""
import os
import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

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

    async def test_storage_failure_hides_local_paths(self):
        with patch.object(os, "open", side_effect=OSError("private folder")):
            with self.assertRaises(HTTPException) as error:
                await scan.scan_crop(UploadFile(BytesIO(self.photo())), "tea", "Tamil", None)
        self.assertEqual(error.exception.status_code, 500)
        self.assertNotIn("private folder", error.exception.detail)

    @unittest.skipUnless(os.name == "posix", "POSIX file modes")
    def test_private_image_permissions(self):
        path = self.folder / image_service.save_image(self.photo())
        self.assertEqual(path.stat().st_mode & 0o077, 0)

    def test_pixels_are_rotated_without_retaining_source_exif(self):
        data = BytesIO()
        tags = Image.Exif()
        tags[274] = 6
        tags[315] = "private artist"
        Image.new("RGB", (70, 120)).save(data, "JPEG", exif=tags)
        path = self.folder / image_service.save_image(data.getvalue())
        with Image.open(path) as stored:
            self.assertEqual(stored.size, (120, 70))
            self.assertFalse(stored.getexif())

    def test_exclusive_open_does_not_remove_original(self):
        original = self.folder / ("a" * 32 + ".jpg")
        original.write_bytes(b"existing")
        with patch.object(image_service, "uuid4") as generate:
            generate.return_value.hex = "a" * 32
            with self.assertRaises(FileExistsError):
                image_service.save_image(self.photo())
        self.assertEqual(original.read_bytes(), b"existing")

    def test_private_overlay_does_not_replace_existing_file(self):
        overlay = self.folder / "sample.cam.jpg"
        image = Image.new("RGB", (24, 36))
        image_service.write_private_jpeg(image, overlay)
        if os.name == "posix":
            self.assertEqual(overlay.stat().st_mode & 0o077, 0)
        with self.assertRaises(FileExistsError):
            image_service.write_private_jpeg(image, overlay)
        with Image.open(overlay) as stored:
            self.assertEqual(stored.size, image.size)

    async def test_invalid_fields_close_without_reading_photo(self):
        for crop, language in [("unknown", "English"), ("rice", "unknown")]:
            upload = UploadFile(BytesIO(self.photo()))
            with patch.object(upload, "read") as read:
                with self.assertRaises(HTTPException) as error:
                    await scan.scan_crop(upload, crop, language, None)
                self.assertEqual(error.exception.status_code, 400)
                read.assert_not_called()
            self.assertTrue(upload.file.closed)

    async def test_failed_rollback_still_cleans_generated_files(self):
        def fail(path, crop):
            path.with_suffix(".cam.jpg").touch()
            raise RuntimeError("private input")

        db = Mock()
        db.rollback.side_effect = RuntimeError("private database")
        with patch.object(scan, "predict_image", fail), self.assertLogs(scan.__name__) as logs:
            with self.assertRaises(HTTPException) as error:
                await scan.scan_crop(UploadFile(BytesIO(self.photo())), "rice", "Hindi", db)
        self.assertEqual(error.exception.status_code, 500)
        self.assertNotIn("private", str(logs.output))
        self.assertEqual(list(self.folder.iterdir()), [])

    async def test_orphaned_overlay_cannot_attach_to_new_scan(self):
        overlay = self.folder / ("d" * 32 + ".cam.jpg")
        overlay.write_bytes(b"previous scan")
        with patch.object(image_service, "uuid4") as generate, \
                patch.object(scan, "predict_image") as predict, self.assertLogs(scan.__name__):
            generate.return_value.hex = "d" * 32
            with self.assertRaises(HTTPException):
                await scan.scan_crop(UploadFile(BytesIO(self.photo())), "tea", "Tamil", Mock())
        predict.assert_not_called()
        self.assertEqual(list(self.folder.iterdir()), [overlay])
        self.assertEqual(overlay.read_bytes(), b"previous scan")
