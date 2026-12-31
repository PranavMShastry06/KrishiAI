import logging
from starlette.concurrency import run_in_threadpool

from fastapi import (
    APIRouter, UploadFile, File,
    Form, Depends, HTTPException
)
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.scan import Scan
from backend.app.services.image_service import (
    save_image, UPLOAD_DIR, MAX_FILE_SIZE
)
from backend.app.services.prediction import predict_image

router = APIRouter(
    prefix="/scan",
    tags=["Crop Scan"]
)

from backend.app.services.registry import CROPS

SUPPORTED_CROPS = list(CROPS)

SUPPORTED_LANGUAGES = [
    "english", "kannada", "hindi",
    "telugu", "tamil", "malayalam"
]

@router.post("/")
async def scan_crop(
    image: UploadFile = File(...),
    crop: str = Form(...),
    language: str = Form("English"),
    db: Session = Depends(get_db)
):
    try:
        crop = crop.strip().lower()
        language = language.strip().lower()

        # Older clients may still request wheat and expect an unsupported record.
        if crop not in SUPPORTED_CROPS and crop != "wheat":
            raise HTTPException(
                status_code=400,
                detail="Unsupported crop"
            )

        if language not in SUPPORTED_LANGUAGES:
            raise HTTPException(
                status_code=400,
                detail="Unsupported language"
            )

        contents = await image.read(MAX_FILE_SIZE + 1)
    finally:
        await image.close()

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Image exceeds 10 MB limit"
        )

    try:
        filename = await run_in_threadpool(save_image, contents)
        del contents
    except OSError:
        raise HTTPException(500, "Unable to save scan") from None
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    photo = UPLOAD_DIR / filename
    overlay = photo.with_suffix(".cam.jpg")
    preserve_overlay = True
    try:
        # A leftover overlay must never appear as evidence for a different scan.
        if overlay.is_symlink() or overlay.exists():
            raise FileExistsError("Overlay already exists")
        preserve_overlay = False
        result = await run_in_threadpool(predict_image,
            UPLOAD_DIR / filename, crop
        )

        scan = Scan(
            crop=crop,
            pest=result["pest"],
            damage_type=result["damage_type"],
            confidence=result["confidence"],
            recommendation=result["recommendation"],
            image_path=filename,
            language=language,
            status=result["status"]
        )

        db.add(scan)
        db.flush()
        scan_id = scan.id
        db.commit()

    except Exception as error:
        logger = logging.getLogger(__name__)
        try:
            db.rollback()
        except Exception as rollback_error:
            logger.warning("Scan rollback failed (%s)", type(rollback_error).__name__)
        logger.error("Scan failed for %s (%s)", crop, type(error).__name__)
        for path in ((photo,) if preserve_overlay else (overlay, photo)):
            try:
                path.unlink(missing_ok=True)
            except OSError:
                logger.warning("Scan rollback left a managed file for cleanup")
        raise HTTPException(
            status_code=500,
            detail="Unable to save scan"
        )

    return {
        "scan_id": scan_id,
        "image": filename,
        "language": language,
        **result
    }
