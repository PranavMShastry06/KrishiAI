"""Use tiny synthetic ZIP files to exercise the APK inventory policy."""
import hashlib
import unittest
import warnings
from tempfile import TemporaryDirectory
from pathlib import Path
from zipfile import ZipFile

import delivery


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.apk = Path(self.enterContext(TemporaryDirectory())) / "field.apk"
        self.inventory = {f"{crop}.{extension}": hashlib.sha256(b"test").hexdigest()
                          for crop in ("maize", "rice", "soybean", "tea")
                          for extension in ("json", "onnx")}

    def package(self, names):
        with ZipFile(self.apk, "w") as archive:
            for name in names:
                archive.writestr("assets/" + name, b"test")

    def test_missing_and_duplicate_metadata_are_ambiguous(self):
        self.package(set(self.inventory) - {"tea.json"})
        with self.assertRaisesRegex(ValueError, "exactly one"):
            delivery.verify_apk(self.apk, self.inventory)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            self.package([*self.inventory, "rice.json"])
        with self.assertRaisesRegex(ValueError, "exactly one"):
            delivery.verify_apk(self.apk, self.inventory)
