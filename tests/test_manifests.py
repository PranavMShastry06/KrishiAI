"""Offline release validation using disposable files only."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import delivery
from ml.verify_migration import verify_releases


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(TemporaryDirectory()))
        self.file = self.folder / "field notes.txt"
        self.file.write_bytes(b"fixture")
        self.hash = delivery.digest(self.file)
        self.manifest = self.folder / "SHA256SUMS.txt"

    def write(self, *names):
        self.manifest.write_bytes("".join(
            f"{self.hash}  {name}\r\n" for name in names
        ).encode())

    def test_portable_manifest(self):
        self.write(self.file.name)
        self.manifest.write_bytes(b"\xef\xbb\xbf" + self.manifest.read_bytes())
        self.assertEqual(delivery.verify_manifest(self.manifest), {self.file})
        for text in ("", "missing", "z" * 64 + "  file"):
            self.manifest.write_text(text)
            with self.assertRaises(ValueError):
                delivery.verify_manifest(self.manifest)

    def test_relative_unique_paths(self):
        for name in (str(self.file.resolve()), "../file", "C:/file", r"..\file"):
            self.write(name)
            with self.assertRaisesRegex(ValueError, "Non-relative"):
                delivery.verify_manifest(self.manifest)
        self.write(self.file.name, "./" + self.file.name)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            delivery.verify_manifest(self.manifest)

    def test_linked_directory_and_special_entries(self):
        for name in (".", "missing"):
            self.write(name)
            with self.assertRaisesRegex(ValueError, "regular"):
                delivery.verify_manifest(self.manifest)
        alias = self.folder / "alias"
        try:
            alias.symlink_to(self.folder, target_is_directory=True)
        except OSError:
            self.skipTest("Directory links unavailable")
        self.write("alias/" + self.file.name)
        with self.assertRaisesRegex(ValueError, "Linked"):
            delivery.verify_manifest(self.manifest)

    def test_legacy_release_rejects_empty_inventory(self):
        legacy = self.folder / "KrishiAI-v0.1.0-demo.3"
        legacy.mkdir()
        (legacy / self.manifest.name).touch()
        with self.assertRaisesRegex(ValueError, "Empty"):
            verify_releases(self.folder)

    def test_field_requires_apk_entry_and_checks_notes(self):
        folder = self.folder / "CropSentry-v1"
        folder.mkdir()
        self.manifest = folder / "SHA256SUMS"
        notes = folder / "Notes.md"
        notes.write_bytes(b"fixture")
        self.write(notes.name)
        with self.assertRaisesRegex(ValueError, "Field checksum"):
            verify_releases(self.folder)
        apk = folder / "CropSentry-Field.apk"
        apk.write_bytes(b"fixture")
        self.write(notes.name, apk.name)
        verify_releases(self.folder)
        notes.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Integrity"):
            verify_releases(self.folder)

    def test_earlier_dual_package_layout(self):
        folder = self.folder / "CropSentry-v0.3.0-9"
        folder.mkdir()
        self.manifest = folder / "SHA256SUMS.txt"
        for name in ("CropSentry-Field.apk", "CropSentry.apk"):
            (folder / name).write_bytes(b"fixture")
        self.write("CropSentry-Field.apk")
        with self.assertRaisesRegex(ValueError, "companion"):
            verify_releases(self.folder)
        self.write("CropSentry-Field.apk", "CropSentry.apk")
        verify_releases(self.folder)

    def test_empty_release_search_cannot_report_success(self):
        with self.assertRaisesRegex(ValueError, "No release"):
            verify_releases(self.folder)
