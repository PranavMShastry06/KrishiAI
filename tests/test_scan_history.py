"""Check SQLite history behavior with an isolated, disposable database."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from backend.app.core.database import Base
from backend.app.routes import history
from backend.app.services import image_service


class HistoryTests(unittest.TestCase):
    def setUp(self):
        engine = create_engine("sqlite://")
        self.addCleanup(engine.dispose)
        Base.metadata.create_all(engine)
        self.db = self.enterContext(Session(engine))
        self.folder = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(image_service, "UPLOAD_DIR", self.folder))

    def test_out_of_range_ids_are_missing_across_routes(self):
        for action in (history.get_scan, history.delete_scan, history.explanation):
            for key in (2**63, -2**63 - 1):
                with self.subTest(action=action.__name__, key=key):
                    with self.assertRaises(HTTPException) as error:
                        action(key, self.db)
                    self.assertEqual(error.exception.status_code, 404)

    def test_delete_commit_failure_preserves_row_and_files(self):
        filename = "a" * 32 + ".jpg"
        photo = self.folder / filename
        overlay = photo.with_suffix(".cam.jpg")
        photo.touch()
        overlay.touch()
        self.db.add(history.Scan(crop="tea", image_path=filename))
        self.db.commit()
        with patch.object(self.db, "commit", side_effect=SQLAlchemyError("private path")):
            with self.assertRaises(HTTPException) as error:
                history.delete_scan(1, self.db)
        self.assertEqual(error.exception.status_code, 500)
        self.assertNotIn("private", error.exception.detail)
        self.assertEqual(history.get_scan(1, self.db).image_path, filename)
        self.assertTrue(photo.exists() and overlay.exists())
