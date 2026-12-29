"""Export CPU graphs and verify classifier parity on attributed gallery images."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import onnxruntime as ort
import torch
from torch.nn.functional import normalize

from backend.app.services.registry import MODELS, load_crop
from ml.model import tensor


class Classifier(torch.nn.Module):
    def __init__(self, model, centroids):
        super().__init__()
        self.model = model
        self.register_buffer("centroids", centroids)

    def forward(self, image):
        pooled = self.model.avgpool(self.model.features(image)).flatten(1)
        return (self.model.classifier(pooled).softmax(1),
                (normalize(pooled) @ self.centroids.T).amax(dim=1))


def decision(outputs, meta):
    scores, similarity = outputs
    return (int(scores.argmax()), bool(similarity.item() >= meta["min_similarity"]),
            bool(scores.max() >= meta["threshold"]))


def runtime_options(crop):
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    # Folding tea batch normalization changed scores beyond the gallery tolerance.
    if crop == "tea":
        options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_DISABLE_ALL
    return options


@torch.no_grad()
def export(crop):
    if not load_crop(crop):
        raise FileNotFoundError(crop)
    model, meta = MODELS.pop(crop)
    graph = Classifier(model, meta["centroids"]).eval()
    gallery = Path("artifacts/demo7-samples")
    with (gallery / "index.csv").open(encoding="utf-8-sig") as stream:
        paths = sorted({gallery / "images" / row["file"] for row in csv.DictReader(stream)
                        if row["crop"] == crop})
    if not paths:
        raise ValueError("Missing gallery for " + crop)
    root = Path("artifacts/mobile")
    root.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=root) as tmp:
        path = Path(tmp) / (crop + ".onnx")
        torch.onnx.export(graph, tensor(paths[0])[None], str(path), dynamo=False,
                          opset_version=17, do_constant_folding=crop != "tea", input_names=["image"],
                          output_names=["probabilities", "similarity"])
        options = runtime_options(crop)
        session = ort.InferenceSession(path.read_bytes(), options, providers=["CPUExecutionProvider"])
        error = 0.0
        for photo in paths:
            image = tensor(photo)[None]
            expected = [value.numpy() for value in graph(image)]
            actual = session.run(None, {"image": image.numpy()})
            for ref, value in zip(expected, actual, strict=True):
                np.testing.assert_allclose(value, ref, atol=1e-5, rtol=0, equal_nan=False)
                error = max(error, float(np.max(np.abs(value - ref))))
            if decision(actual, meta) != decision(expected, meta):
                raise ValueError(f"Decision mismatch for {photo.name}")
        report = {key: meta[key] for key in ("labels", "mapping", "threshold",
                                             "min_similarity", "fingerprint")}
        report.update(images=len(paths), max_absolute_error=error, bytes=path.stat().st_size)
        path.replace(root / path.name)
        (root / (crop + ".json")).write_text(json.dumps(report, indent=2), encoding="utf8")
        print(crop, report, flush=True)


if __name__ == "__main__":
    for name in ("rice", "maize", "soybean", "tea"):
        export(name)
