from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import torch

from ml.secondary import APPROVED, approved_run, calibrate


class SecondaryTests(unittest.TestCase):
    def test_only_approved_panels(self):
        for name, fingerprint in APPROVED.items():
            self.assertEqual(approved_run(Path("ml") / name), fingerprint[:12])
        with TemporaryDirectory() as tmp:
            changed = Path(tmp) / "soybean_fresh.csv"
            changed.write_bytes(Path("ml/soybean_fresh.csv").read_bytes() + b"\n")
            with self.assertRaises(ValueError):
                approved_run(changed)

    def test_temperature_preserves_decisions(self):
        head = torch.nn.Sequential(torch.nn.Linear(3, 3))
        with torch.no_grad():
            head[0].weight.copy_(torch.eye(3))
            head[0].bias.fill_(.1)
        x = torch.eye(3)
        before = head(x)
        result = calibrate(head, x, torch.arange(3))
        self.assertEqual(result["temperature"], .5)
        self.assertLess(result["validation_nll"], result["validation_nll_before"])
        torch.testing.assert_close(head(x), before / result["temperature"])
        result = calibrate(head, x, torch.tensor([1, 2, 0]))
        self.assertEqual(result["temperature"], 2.)
        torch.testing.assert_close(head(x), before)
