import unittest
import torch
from ml.model import MODELS, network, explain
from backend.app.services.prediction import predict_image


class ModelTests(unittest.TestCase):
    def test_unsupported(self):
        self.assertIsNone(predict_image(None, "unavailable")["confidence"])

    def test_architecture_shapes_only(self):
        torch.set_num_threads(2)
        for name in MODELS:
            model = network(name, 3).eval()
            _, _, heat = explain(model, torch.zeros(1,3,224,224))
            self.assertEqual(tuple(heat.shape), (7,7))
            self.assertTrue(torch.isfinite(heat).all())
            self.assertFalse(heat.requires_grad)
