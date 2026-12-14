from PIL import Image, ImageOps, ImageStat
from backend.app.services.registry import MODELS, load_models


def predict_image(image_path, crop):
    result = dict(crop=crop, pest=None, damage_type=None, confidence=None,
                  recommendation=None, status="unsupported", message="No validated model for this crop")
    if crop not in MODELS:
        return result
    from torch.nn.functional import normalize
    from ml.model import explain, tensor
    model, meta = MODELS[crop]
    result.update(experimental=meta.get("experimental", True), model=meta["arch"])
    with Image.open(image_path) as im:
        if min(im.size) < 64 or ImageStat.Stat(im.convert("L")).stddev[0] < 4:
            result.update(status="uncertain", message="Photo too small or low contrast. Retake in daylight.")
            return result
    index, score, heat, pooled = explain(model, tensor(image_path).unsqueeze(0), pooled=True)
    similarity = (normalize(pooled) @ meta["centroids"].T).max().item()
    if not similarity >= meta["min_similarity"]:
        result.update(status="uncertain", message="Image outside reviewed examples. Check crop and retake.")
        return result
    result.update(confidence=score, status="uncertain", message="Retake or seek expert review")
    if not score >= meta["threshold"]:
        return result
    label = meta["labels"][index]
    if heat.max() > 0:
        with Image.open(image_path) as im:
            mask = Image.fromarray((heat.numpy()*255).astype("uint8")).resize(im.size, Image.Resampling.BILINEAR)
            colors = ImageOps.colorize(mask, "#122943", "#ffb020")
            Image.blend(im.convert("RGB"), colors, .44).save(image_path.with_suffix(".cam.jpg"))
    advice = {
        "dead_heart": "Check other central shoots for wilting. Confirm the cause before treatment.",
        "white_head": "Check nearby earheads. Ask a local expert to distinguish other causes of whitening.",
        "chewing": "Look for fresh holes on nearby plants. Confirm the cause with a local crop expert before treatment.",
        "healthy": "No clear damage recognized. Continue monitoring new leaves.",
        "non_insect": "The image resembles non-insect damage. Ask a crop expert to check for other causes."
    }
    result.update(status="completed", damage_type=label, pest=meta["mapping"][label] or None,
                  message="Experimental symptom match. Other causes are possible.",
                  recommendation=advice.get(label, "Ask a crop expert to confirm the cause."))
    return result
