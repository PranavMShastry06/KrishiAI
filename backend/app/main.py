from backend.app.services.registry import MODELS, load_models, availability

from fastapi import FastAPI
from contextlib import asynccontextmanager

from backend.app.core.database import engine, Base
from backend.app.models.scan import Scan
from backend.app.routes import history, scan

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    load_models()
    yield

app = FastAPI(
    title="Krishi AI",
    description="AI-powered crop damage and insect identification system",
    version="1.0.0",
    lifespan=lifespan
)

@app.middleware("http")
async def private_responses(request, call_next):
    """Keep photos and scan metadata out of shared HTTP caches."""
    response = await call_next(request)
    if request.url.path.startswith(("/scan/", "/history/")):
        response.headers["Cache-Control"] = "private, no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
    return response


app.include_router(history.router)
app.include_router(scan.router)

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
        "model_loaded": bool(MODELS), "loaded_crops": sorted(MODELS)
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


@app.get("/models")
def models():
    return availability()

