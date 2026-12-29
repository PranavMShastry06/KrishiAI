"""Synthetic audit fixtures exercise leakage handling without committing photographs."""
import unittest
from io import BytesIO
from PIL import Image
from ml.tea_audit import inspect, pairs


class InventoryTests(unittest.TestCase):
    def test_corrupt_never_eligible(self):
        item = inspect(("B", "invalid", "leaf", "Healthy", b"not a file"))
        self.assertIn("error", item)
        self.assertNotIn("pixels", item)

    def test_metadata_only_difference(self):
        from PIL.PngImagePlugin import PngInfo
        records = []
        for n in range(2):
            out = BytesIO()
            info = PngInfo()
            info.add_text("comment", str(n))
            Image.new("RGB", (64, 64), "green").save(out, "PNG", pnginfo=info)
            records.append(inspect(("B", str(n), "leaf", "Healthy", out.getvalue())))
        self.assertNotEqual(records[0]["sha256"], records[1]["sha256"])
        self.assertEqual(records[0]["pixels"], records[1]["pixels"])
        self.assertEqual(list(pairs(records)), [("1", "0", 0, 0)])

    def test_hamming_boundary(self):
        def row(name, d, p):
            return dict(id=name, dhash=d, phash=p)
        for d, p, expected in [(15,63,1),(31,31,1),(31,63,0)]:
            self.assertEqual(len(list(pairs([row("a",0,0), row("b",d,p)]))), expected)
