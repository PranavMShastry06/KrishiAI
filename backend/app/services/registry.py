"""Trusted local crop checkpoints. A failed refresh leaves the previous model intact."""
from pathlib import Path
import logging

CROPS = ("maize", "rice", "soybean", "tea")
MODELS = {}

# A valid tensor shape alone cannot establish crop or pest compatibility.
DAMAGE_CAUSES = {
    "maize": {"chewing": "Fall armyworm"},
    "rice": {"dead_heart": "Stem borer", "white_head": "Stem borer"},
    "soybean": {"chewing": "Caterpillar or semilooper"},
    "tea": {"punctures": "Tea mosquito bug"},
}


def load_crop(crop, root=Path("artifacts")):
    if crop not in CROPS:
        raise ValueError("Unknown crop")
    path = root / f"{crop}.pt"
    if not path.is_file():
        MODELS.pop(crop, None)
        return False
    import torch
    from ml.model import network
    torch.set_num_threads(min(2, torch.get_num_threads()))
    meta = torch.load(path, map_location="cpu", weights_only=True)
    required = {"crop", "arch", "labels", "mapping", "state", "threshold",
                "min_similarity", "centroids"}
    if not isinstance(meta, dict) or not required.issubset(meta):
        raise ValueError("Incomplete checkpoint")
    labels = meta["labels"]
    if (not isinstance(labels, (list, tuple)) or
            not all(isinstance(label, str) and label.strip() for label in labels) or
            not isinstance(meta["mapping"], dict) or not isinstance(meta["state"], dict)):
        raise ValueError("Malformed checkpoint fields")
    # bool is a subclass of int but must never be treated as a calibrated gate.
    if any(type(meta[key]) not in (float, int) for key in ("threshold", "min_similarity")):
        raise ValueError("Non-numeric deployment gate")
    if (meta["crop"] != crop or len(set(labels)) != len(labels) or
            set(labels) != set(meta["mapping"]) or
            not {"healthy", "non_insect"} <= set(labels) or
            not 0 < meta["threshold"] <= 1 or not -1 <= meta["min_similarity"] <= 1):
        raise ValueError("Invalid deployment metadata")
    expected = {"healthy": "", "non_insect": "", **DAMAGE_CAUSES[crop]}
    if meta["mapping"] != expected:
        raise ValueError("Invalid crop and pest attribution")
    model = network(meta["arch"], len(labels))
    model.load_state_dict(meta.pop("state"))
    # Verify deployed values after dtype conversion, including BatchNorm buffers.
    for value in model.state_dict().values():
        if value.is_floating_point() and not torch.isfinite(value).all():
            raise ValueError("Non-finite checkpoint state")
    centroid = meta["centroids"]
    width = next(layer.in_features for layer in model.classifier if isinstance(layer, torch.nn.Linear))
    if (not isinstance(centroid, torch.Tensor) or centroid.dtype != torch.float32 or
            tuple(centroid.shape) != (len(labels), width) or not torch.isfinite(centroid).all()):
        raise ValueError("Incompatible feature centroids")
    # Cosine comparison normalizes the input only. Reject scaled or zero reference rows.
    norms = torch.linalg.vector_norm(centroid, dim=1)
    if not torch.allclose(norms, torch.ones_like(norms), atol=1e-5):
        raise ValueError("Expected unit-length reference centroids")
    MODELS[crop] = model.eval(), meta
    return True


def load_models(root=Path("artifacts")):
    for crop in CROPS:
        try:
            load_crop(crop, root)
        except Exception:
            logging.exception("Could not refresh %s", crop)


def availability():
    snapshot = MODELS.copy()
    return {crop: ({"status": "experimental", "architecture": snapshot[crop][1]["arch"],
                    "labels": list(snapshot[crop][1]["labels"]),
                    "version": snapshot[crop][1].get("fingerprint")}
                   if crop in snapshot else {"status": "unsupported"}) for crop in CROPS}
