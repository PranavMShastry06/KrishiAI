"""No plant or model scores are needed to test the pre-inference gates."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PIL import Image
from backend.app.services import prediction


class InputRejections(TestCase):
    def test_gate_order_and_no_fabricated_scores(self):
        with TemporaryDirectory() as folder, patch.dict(
            prediction.MODELS, {"tea": (None, {"arch": "fixture"})}
        ):
            path = Path(folder) / "control.png"
            for side, reason in [(63, "size"), (64, "contrast"), (128, "backing")]:
                im = Image.new("RGB", (side, side), "black")
                if reason == "backing":
                    im.paste("white", (30, 30, 90, 90))
                im.save(path)
                result = prediction.predict_image(path, "tea")
                self.assertEqual(result["rejection"], reason)
                self.assertEqual(result["status"], "uncertain")
                self.assertIsNone(result["confidence"])
                self.assertNotIn("diagnostics", result)
                self.assertIsNone(result["pest"])

    def test_deployed_scores_match_single_forward_pass(self):
        from backend.app.services.registry import load_crop
        from ml.export_mobile import Classifier
        from ml.model import tensor
        import torch

        with TemporaryDirectory() as folder, patch.dict(prediction.MODELS):
            if not load_crop("maize"):
                self.skipTest("Private maize checkpoint is unavailable")
            path = Path(folder) / "contrast.png"
            im = Image.new("RGB", (128, 128), "black")
            im.paste("white", (0, 0, 64, 128))
            im.save(path)
            model, meta = prediction.MODELS["maize"]
            with torch.no_grad():
                scores, similarity = Classifier(model, meta["centroids"]).eval()(tensor(path)[None])
            actual = prediction.predict_image(path, "maize")
            diag = actual["diagnostics"]
            self.assertEqual(diag["scores"], dict(zip(meta["labels"], scores[0].tolist())))
            self.assertAlmostEqual(diag["similarity"], similarity.item(), places=5)
            self.assertEqual(diag["threshold"], meta["threshold"])
            if similarity.item() < meta["min_similarity"]:
                self.assertEqual(actual["rejection"], "similarity")
                self.assertIsNone(actual["confidence"])
                self.assertIsNone(actual["pest"])

    def test_nonfinite_outputs_never_become_diagnostics(self):
        import torch

        with TemporaryDirectory() as folder:
            path = Path(folder) / "control.png"
            photo = Image.new("RGB", (128, 128))
            photo.paste("white", (0, 0, 64, 128))
            photo.save(path)
            fixture = (None, {"arch": "test", "centroids": torch.eye(2)})
            with patch.dict(prediction.MODELS, {"rice": fixture}):
                for invalid in ("logits", "features"):
                    scores = [float("nan")] if invalid == "logits" else [1.0]
                    pooled = torch.tensor([[float("inf") if invalid == "features" else 1., 0.]])
                    with patch("ml.model.explain", return_value=(0, scores[0], None, pooled, scores)):
                        with self.assertRaisesRegex(ValueError, "Non-finite"):
                            prediction.predict_image(path, "rice")
