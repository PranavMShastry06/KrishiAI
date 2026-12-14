
def predict_image(image_path, crop):
    return {
        "crop": crop,
        "pest": None,
        "damage_type": None,
        "confidence": None,
        "recommendation": None,
        "status": "pending",
        "message": "AI model is not loaded yet"
    }