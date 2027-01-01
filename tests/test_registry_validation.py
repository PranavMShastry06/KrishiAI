"""Isolate checkpoint validation from the actual private model weights."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import torch

from backend.app.services import registry


class DeploymentMetadataTests(TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.path = self.root / "maize.pt"
        self.model = torch.nn.Module()
        self.model.classifier = torch.nn.Sequential(torch.nn.Linear(2, 3))
        self.enterContext(patch("ml.model.network", return_value=self.model))
        self.enterContext(patch.dict(registry.MODELS, clear=True))
        self.meta = {
            "crop": "maize", "arch": "efficientnet_b0",
            "labels": ["chewing", "healthy", "non_insect"],
            "mapping": {"chewing": "Fall armyworm", "healthy": "", "non_insect": ""},
            "state": self.model.state_dict(), "threshold": 0.8, "min_similarity": 0.4,
            "centroids": torch.tensor([[1., 0.], [0., 1.], [-1., 0.]]),
        }

    def rejected(self, **overrides):
        torch.save({**self.meta, **overrides}, self.path)
        with self.assertRaises(ValueError):
            registry.load_crop("maize", self.root)
        self.assertNotIn("maize", registry.MODELS)

    def test_malformed_metadata(self):
        for bad in ({"labels": [None, []]}, {"mapping": []}, {"state": False}):
            self.rejected(**bad)
        del self.meta["arch"]
        self.rejected()

    def test_gate_types_and_boundaries(self):
        for key in ("threshold", "min_similarity"):
            for value in (True, False, "0.7", None, float("nan"), float("inf")):
                self.rejected(**{key: value})
        self.rejected(threshold=0)
        self.rejected(min_similarity=-1.1)
        torch.save({**self.meta, "threshold": 1, "min_similarity": -1}, self.path)
        self.assertTrue(registry.load_crop("maize", self.root))

    def test_pest_identity_and_control_classes(self):
        for label in self.meta["mapping"]:
            self.rejected(mapping={**self.meta["mapping"], label: "Stem borer"})
        self.rejected(labels=["healthy", "non_insect"],
                      mapping={"healthy": "", "non_insect": ""})
        self.assertEqual(set(registry.DAMAGE_CAUSES), set(registry.CROPS))

    def test_cosine_reference_contract(self):
        reference = self.meta["centroids"]
        for value in (None, reference.double(), reference[:2], reference * 2,
                      torch.zeros_like(reference), reference * float("nan")):
            self.rejected(centroids=value)

    def test_failed_refresh_keeps_live_network(self):
        torch.save(self.meta, self.path)
        self.assertTrue(registry.load_crop("maize", self.root))
        before = registry.MODELS["maize"]
        invalid = {k: v.clone() for k, v in self.meta["state"].items()}
        invalid["classifier.0.bias"][0] = float("inf")
        torch.save({**self.meta, "state": invalid}, self.path)
        import copy
        with patch("ml.model.network", return_value=copy.deepcopy(self.model)):
            with self.assertRaisesRegex(ValueError, "Non-finite"):
                registry.load_crop("maize", self.root)
        self.assertIs(registry.MODELS["maize"], before)
        self.assertTrue(torch.isfinite(before[0].classifier[0].bias).all())

    def test_availability_cannot_mutate_model_labels(self):
        torch.save(self.meta, self.path)
        registry.load_crop("maize", self.root)
        registry.availability()["maize"]["labels"].clear()
        self.assertEqual(registry.availability()["maize"]["labels"], self.meta["labels"])
