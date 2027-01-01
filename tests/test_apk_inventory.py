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

    def test_inventory_has_unique_keys_and_sha256_strings(self):
        for text in ['[]', '{"key":1}', '{"key":"short"}', '{"key":1,"key":2}']:
            self.apk.write_text(text)
            with self.assertRaises(ValueError):
                delivery.read_inventory(self.apk)

    def test_training_checkpoints_do_not_ship_with_inference_graphs(self):
        self.package(self.inventory)
        delivery.verify_apk(self.apk, self.inventory)
        for extra in ("models/latest.PT", "trial.pth", "run.ckpt", "net.safetensors"):
            self.package([*self.inventory, extra])
            with self.assertRaisesRegex(ValueError, "training checkpoint"):
                delivery.verify_apk(self.apk, self.inventory)
