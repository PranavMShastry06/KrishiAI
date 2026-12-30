from PIL import Image, ImageOps, ImageStat
from backend.app.services.registry import MODELS, load_models


def predict_image(image_path, crop):
    result = dict(crop=crop, pest=None, damage_type=None, confidence=None,
                  recommendation=None, status="unsupported", message="No validated model for this crop")
    if crop not in MODELS:
        return result
    from torch.nn.functional import normalize
    from ml.model import explain, image_tensor
    model, meta = MODELS[crop]
    result.update(experimental=meta.get("experimental", True), model=meta["arch"])
    with Image.open(image_path) as im:
        if min(im.size) < 64 or ImageStat.Stat(im.convert("L")).stddev[0] < 4:
            result.update(status="uncertain", message="Photo too small or low contrast. Retake in daylight.")
            return result
        rgb = im.convert("RGB")
    if crop == "tea":
        from ml.tea_photo import plain_backing
        if not plain_backing(rgb):
            result.update(status="uncertain", message="Place one tea leaf on plain white paper and retake.")
            return result
    index, score, heat, pooled = explain(model, image_tensor(rgb).unsqueeze(0), pooled=True)
    similarity = (normalize(pooled) @ meta["centroids"].T).max().item()
    if not similarity >= meta["min_similarity"]:
        result.update(status="uncertain", message="Image outside reviewed examples. Check crop and retake.")
        return result
    result.update(confidence=score, status="uncertain", message="Retake or seek expert review")
    if not score >= meta["threshold"]:
        return result
    label = meta["labels"][index]
    if heat.max() > 0:
        mask = Image.fromarray((heat.numpy()*255).astype("uint8")).resize(rgb.size, Image.Resampling.BILINEAR)
        colors = ImageOps.colorize(mask, "#122943", "#ffb020")
        Image.blend(rgb, colors, .44).save(image_path.with_suffix(".cam.jpg"))
    advice = {
        "punctures": "Check tender tea leaves for dark puncture marks. Green mirid injury and blister blight can look similar. Ask a local crop expert before treatment.",
        "dead_heart": "Check other central shoots for wilting. Confirm the cause before treatment.",
        "white_head": "Check nearby earheads. Ask a local expert to distinguish other causes of whitening.",
        "chewing": "Look for fresh holes on nearby plants. Confirm the cause with a local crop expert before treatment.",
        "healthy": "No clear damage recognized. Continue monitoring new leaves.",
        "non_insect": "The image resembles non-insect damage. Ask a crop expert to check for other causes."
    }
    result.update(status="completed", damage_type=label, pest=meta["mapping"][label] or None,
                  message="Experimental symptom match. Other causes are possible.",
                  recommendation=advice.get(label, "Ask a crop expert to confirm the cause."))
    if crop == "soybean":
        result["recommendation"] += (
            " Soybean scans can miss chewing damage. Inspect leaves even if the result says healthy."
        )
    return result
