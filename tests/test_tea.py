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


class DeploymentTests(unittest.TestCase):
    def test_each_gate_is_mandatory(self):
        from ml.tea_train import passes
        baseline = {"macro avg": {"f1-score": .70}, "accepted":20, "correct_accepted":17,
                    "false_alerts":0, "accepted_damage_correct":5, "damage_only":10}
        self.assertTrue(passes(baseline))
        for key, value in [("macro avg",{"f1-score":.699}), ("false_alerts",1),
                           ("correct_accepted",16), ("accepted_damage_correct",4),
                           ("accepted",0), ("damage_only",0)]:
            self.assertFalse(passes({**baseline, key:value}))

    def test_unapproved_manifest_is_rejected(self):
        from ml.tea_train import panel, APPROVED
        from pathlib import Path
        with self.assertRaises(ValueError):
            panel(Path(__file__), APPROVED)


class AssamTests(unittest.TestCase):
    def test_group_is_class_specific_and_one_based(self):
        from ml.tea_assam import family
        def key(number,label="a"):
            return family(dict(label=label,name=f"leaf{number}.jpg"))
        self.assertEqual(key(6001),("B-a-0001",4))
        self.assertEqual(key(1500)[0],key(13500)[0])
        self.assertNotEqual(key(1)[0],key(1,"b")[0])


class BackingTests(unittest.TestCase):
    def test_plain_paper_and_field(self):
        from ml.tea_photo import plain_backing
        for color, expected in [((135,135,185),True),((134,134,134),False),
                                ((140,191,140),False),((40,160,30),False)]:
            self.assertEqual(plain_backing(Image.new("RGB",(127,88),color)),expected)
