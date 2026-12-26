"""Exercise offline package integrity and deployment policy without executing ADB."""
import tempfile
import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
import delivery


class DeliveryTests(unittest.TestCase):
    def test_device_selection(self):
        for listing in ("", "usb unauthorized", "a offline", "a device\nb device"):
            with self.assertRaises(ValueError):
                delivery.serial_from(listing)
        self.assertEqual(delivery.serial_from("List of devices attached\nusb\tdevice"), "usb")

    @patch("delivery.subprocess.check_output")
    def test_install_keeps_data(self, command):
        command.side_effect = ["usb device", "Success", "", "Status: ok", "123"]
        delivery.deploy(Path("fixture.apk"))
        calls = [args.args[0] for args in command.call_args_list]
        self.assertEqual(calls[1][1:], ["-s","usb","install","-r","fixture.apk"])
        self.assertNotIn("uninstall", str(calls))

    def test_checksum_failure(self):
        with tempfile.TemporaryDirectory() as name:
            folder = Path(name)
            (folder/"android").mkdir()
            apk = folder/"android/KrishiAI-debug.apk"
            with ZipFile(apk, "w") as z:
                for crop in ("rice","maize","soybean"):
                    for suffix in ("json","onnx"):
                        z.writestr(f"assets/{crop}.{suffix}",b"fixture")
            metadata = folder/"docs/metrics/mobile-assets.json"
            metadata.parent.mkdir(parents=True)
            approved = {f"{crop}.{suffix}":hashlib.sha256(b"fixture").hexdigest()
                        for crop in ("rice","maize","soybean") for suffix in ("json","onnx")}
            metadata.write_text(json.dumps(approved))
            def manifest():
                (folder/"SHA256SUMS.txt").write_text(
                    delivery.digest(apk)+" android/KrishiAI-debug.apk\n"+
                    delivery.digest(metadata)+" docs/metrics/mobile-assets.json")
            manifest()
            self.assertEqual(delivery.verify(folder),apk)
            approved["rice.onnx"] = hashlib.sha256(b"other").hexdigest()
            metadata.write_text(json.dumps(approved))
            manifest()
            with self.assertRaisesRegex(ValueError,"Changed model asset"):
                delivery.verify(folder)
            apk.write_bytes(b"broken")
            with self.assertRaises(ValueError):
                delivery.verify(folder)
