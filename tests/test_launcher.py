"""Launcher safety checks that never contact real devices or stop processes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import demo_launcher as demo


class LauncherTests(unittest.TestCase):
    def test_invalid_session_cannot_create_stop_file(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            active = root / "launcher.id"
            active.write_text("../outside")
            with patch.object(demo, "ART", root), patch.object(demo, "ACTIVE", active):
                with self.assertRaises(RuntimeError):
                    demo.stop()
                self.assertEqual(list(root.iterdir()), [active])

    def test_no_weights_blocks_inference_start(self):
        with patch.object(demo, "check", return_value=[]):
            with self.assertRaisesRegex(RuntimeError, "No model"):
                demo.start()

    def test_dependency_mismatch(self):
        with patch.object(demo.packages, "version", return_value="0"):
            self.assertIn("fastapi==0.168.0", demo.missing())

    def test_usb_forwarding_is_scoped(self):
        header = "List of devices attached\n"
        for listing, calls in [("", 1), ("a\tunauthorized", 1), ("a\tdevice\nb\tdevice", 1),
                               ("a\tdevice", 3)]:
            with self.subTest(listing=listing), patch.object(demo.shutil, "which", return_value=__file__), \
                    patch.object(demo.subprocess, "check_output",
                                 side_effect=[header + listing, "", ""]) as adb, patch("builtins.print"):
                demo.android()
                self.assertEqual(adb.call_count, calls)
                if calls == 3:
                    self.assertEqual(adb.call_args.args[0][1:],
                                     ["-s", "a", "reverse", "--no-rebind", "tcp:8000", "tcp:8000"])
