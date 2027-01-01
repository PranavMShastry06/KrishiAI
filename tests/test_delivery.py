"""Exercise offline package integrity and deployment policy without executing ADB."""
import tempfile
import hashlib
import json
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
import delivery


class DeliveryTests(unittest.TestCase):
    @patch("delivery.shutil.which", return_value=None)
    @patch("delivery.subprocess.check_output")
    def test_missing_platform_tools_has_actionable_error(self, command, which):
        with tempfile.TemporaryDirectory() as tmp, patch.object(delivery,"SDK",Path(tmp)):
            with self.assertRaisesRegex(RuntimeError, "Platform-Tools"):
                delivery.deploy(Path("fixture.apk"))
            command.assert_not_called()

    def test_device_selection(self):
        for listing in ("", "usb unauthorized", "a offline", "a device\nb device"):
            with self.assertRaises(ValueError):
                delivery.serial_from(listing)
        self.assertEqual(delivery.serial_from("List of devices attached\nusb\tdevice"), "usb")

    @patch("delivery.shutil.which", return_value=__file__)
    @patch("builtins.print")
    @patch("delivery.subprocess.check_output")
    def test_install_keeps_data(self, command, output, which):
        command.side_effect = ["usb device", "Success", "", "Status: ok", "123"]
        delivery.deploy(Path("fixture.apk"))
        calls = [args.args[0] for args in command.call_args_list]
        self.assertEqual(calls[1][1:], ["-s","usb","install","-r","fixture.apk"])
        self.assertNotIn("uninstall", str(calls))
        output.assert_any_call("Installed with data preservation.")

    @patch("delivery.shutil.which", return_value=__file__)
    @patch("delivery.subprocess.check_output")
    def test_refuse_unauthorized_device_before_install(self, command, which):
        command.return_value = "usb unauthorized"
        with self.assertRaisesRegex(ValueError, "authorize"):
            delivery.deploy(Path("fixture.apk"))
        self.assertEqual(command.call_count, 1)

    @patch("delivery.shutil.which", return_value=__file__)
    @patch("delivery.subprocess.check_output")
    def test_signing_conflict_stops_before_launch(self, command, which):
        command.side_effect = ["usb device", subprocess.CalledProcessError(
            1, "install", output="INSTALL_FAILED_UPDATE_INCOMPATIBLE")]
        with self.assertRaisesRegex(RuntimeError, "INSTALL_FAILED_UPDATE_INCOMPATIBLE"):
            delivery.deploy(Path("fixture.apk"))
        self.assertEqual(command.call_count, 2)
        self.assertNotIn("uninstall", str(command.call_args_list))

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

    @patch("delivery.shutil.which", return_value=__file__)
    @patch("builtins.print")
    @patch("delivery.subprocess.check_output")
    def test_field_uses_separate_id_and_original_activity(self, command, output, which):
        command.side_effect = ["usb device", "Success", "", "Status: ok", "123"]
        delivery.deploy(Path("field.apk"), field=True)
        calls = [args.args[0] for args in command.call_args_list]
        self.assertEqual(calls[1][-3:], ["install", "-r", "field.apk"])
        self.assertEqual(calls[3][-1], "in.krishi.krishi_ai.field/in.krishi.krishi_ai.MainActivity")
        self.assertEqual(calls[4][-1], "in.krishi.krishi_ai.field")

    @patch("delivery.shutil.which", return_value=__file__)
    @patch("builtins.print")
    @patch("delivery.subprocess.check_output")
    def test_timeout_never_retries_or_launches(self, command, output, which):
        command.side_effect = ["usb device", subprocess.TimeoutExpired("install", 240)]
        with self.assertRaisesRegex(RuntimeError, "status unknown"):
            delivery.deploy(Path("field.apk"), field=True)
        self.assertEqual(command.call_count, 2)
        output.assert_not_called()

    @patch("delivery.shutil.which", return_value=__file__)
    @patch("builtins.print")
    @patch("delivery.subprocess.check_output")
    def test_ambiguous_install_output(self, command, output, which):
        for result in ("", "Success\nFailure", "Error: install failed\nSuccess"):
            command.reset_mock()
            command.side_effect = ["usb device", result]
            with self.assertRaisesRegex(RuntimeError, "Update failed"):
                delivery.deploy(Path("field.apk"))
            self.assertEqual(command.call_count, 2)

    @patch("delivery.shutil.which", return_value=__file__)
    @patch("builtins.print")
    @patch("delivery.subprocess.check_output")
    def test_forwarding_conflict_keeps_offline_launch(self, command, output, which):
        command.side_effect = ["usb device", "Success", subprocess.CalledProcessError(
            1, "reverse"), "Status: ok", "123"]
        delivery.deploy(Path("field.apk"), field=True)
        self.assertEqual(command.call_args_list[2].args[0][-4:],
                         ["reverse", "--no-rebind", "tcp:8000", "tcp:8000"])
        output.assert_any_call("USB forwarding unavailable. Use on-device mode.")
        self.assertEqual(command.call_count, 5)

    @patch("delivery.shutil.which", return_value=__file__)
    @patch("builtins.print")
    @patch("delivery.subprocess.check_output")
    def test_unconfirmed_activity_skips_pid_check(self, command, output, which):
        command.side_effect = ["usb device", "Success", "", "Status: ok-ish"]
        with self.assertRaisesRegex(RuntimeError, "activity startup"):
            delivery.deploy(Path("fixture.apk"))
        self.assertEqual(command.call_count, 4)

    @patch("delivery.shutil.which", return_value=__file__)
    @patch("builtins.print")
    @patch("delivery.subprocess.check_output")
    def test_only_positive_numeric_process_ids_confirm_launch(self, command, output, which):
        for result in ("", "0", "pidof unavailable", subprocess.CalledProcessError(1, "pidof")):
            command.side_effect = ["usb device", "Success", "", "Status: ok", result]
            with self.assertRaisesRegex(RuntimeError, "Installed, but"):
                delivery.deploy(Path("fixture.apk"))
        command.side_effect = ["usb device", "Success", "", "Status: ok", "123 456"]
        delivery.deploy(Path("fixture.apk"))
