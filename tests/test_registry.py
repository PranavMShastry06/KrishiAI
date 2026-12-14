from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from backend.app.services.registry import availability, load_crop, MODELS, CROPS


class RegistryTests(unittest.TestCase):
    def test_uninstalled_and_unknown(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(MODELS, clear=True):
            self.assertFalse(load_crop("rice", Path(tmp)))
            self.assertEqual(set(availability()), set(CROPS))
            self.assertTrue(all(item["status"]=="unsupported" for item in availability().values()))
            with self.assertRaises(ValueError):
                load_crop("../maize", Path(tmp))

    @unittest.skipUnless(Path("artifacts/maize.pt").exists(), "Requires trained local pilot")
    def test_isolated_refresh(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(MODELS, clear=True):
            self.assertTrue(load_crop("maize"))
            before = MODELS["maize"]
            self.assertFalse(load_crop("rice", Path(tmp)))
            self.assertIs(MODELS["maize"], before)
            import torch
            torch.save({"labels": [], "crop":"rice"}, Path(tmp)/"maize.pt")
            with self.assertRaises(ValueError):
                load_crop("maize", Path(tmp))
            self.assertIs(MODELS["maize"], before)
            self.assertEqual(availability()["maize"]["status"], "experimental")
