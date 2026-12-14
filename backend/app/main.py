
from fastapi import FastAPI

app = FastAPI(
    title="Krishi AI",
    description="AI-powered crop damage and insect identification system",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "application": "Krishi AI",
        "status": "online",
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "model_loaded": False
    }


@app.get("/crops")
def crops():
    return {
        "supported_crops": [
            "Rice",
            "Maize",
            "Wheat",
            "Soybean"
        ]
    }


@app.get("/languages")
def languages():
    return {
        "supported_languages": [
            "English",
            "Kannada",
            "Hindi",
            "Telugu",
            "Tamil",
            "Malayalam"
        ]
    }
