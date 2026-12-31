"""Check SQLite history behavior with an isolated, disposable database."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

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
