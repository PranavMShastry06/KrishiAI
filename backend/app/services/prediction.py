import logging
from pathlib import Path

from PIL import Image, ImageOps

MODELS = {}


def load_models():
    MODELS.clear()
    for crop in ("rice","wheat","soybean","maize"):
        path = Path("artifacts") / (crop + ".pt")
        if not path.exists():
            continue
        try:
            import torch
            from ml.model import network
            saved = torch.load(path, map_location="cpu", weights_only=True)
            if saved["crop"] != crop or not 0 < saved["threshold"] <= 1:
                raise ValueError("Invalid deployment metadata")
            model = network(saved["arch"], len(saved["labels"]))
            model.load_state_dict(saved.pop("state"))
            MODELS[crop] = model.eval(), saved
        except Exception:
            logging.exception("Cannot load %s", crop)


def predict_image(image_path, crop):
    result = dict(crop=crop, pest=None, damage_type=None, confidence=None,
                  recommendation=None, status="pending", message="AI model is not loaded yet")
    if crop not in MODELS:
        return result
    from ml.model import explain, tensor
    model, meta = MODELS[crop]
    index, score, heat = explain(model, tensor(image_path).unsqueeze(0))
    result.update(confidence=score, status="uncertain", message="Retake or seek expert review")
    if score < meta["threshold"]:
        return result
    label = meta["labels"][index]
    if heat.max() > 0:
        with Image.open(image_path) as im:
            mask = Image.fromarray((heat.numpy()*255).astype("uint8")).resize(im.size, Image.Resampling.BILINEAR)
            colors = ImageOps.colorize(mask, "#122943", "#ffb020")
            Image.blend(im.convert("RGB"), colors, .44).save(image_path.with_suffix(".cam.jpg"))
    result.update(status="completed", damage_type=label, pest=meta["mapping"][label] or None,
                  message="Probable class only", recommendation="Confirm with a local agronomist before treatment.")
    return result
