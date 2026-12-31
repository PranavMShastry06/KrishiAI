
import logging
import re

from fastapi import APIRouter, Depends, HTTPException
from backend.app.services import image_service
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from backend.app.core.database import get_db
from backend.app.models.scan import Scan

router = APIRouter(
    prefix="/history",
    tags=["Scan History"]
)

def _stored_scan(db, scan_id):
    # SQLite INTEGER keys are signed 64-bit. Python accepts larger integers.
    if not -(1 << 63) <= scan_id < (1 << 63):
        return None
    return db.get(Scan, scan_id)


@router.get("/")
def get_history(db: Session = Depends(get_db)):
    return db.query(Scan).order_by(
        Scan.created_at.desc(), Scan.id.desc()
    ).all()

@router.get("/{scan_id}")
def get_scan(scan_id: int, db: Session = Depends(get_db)):
    scan = _stored_scan(db, scan_id)

    if not scan:
        raise HTTPException(
            status_code=404,
            detail="Scan not found"
        )

    return scan

@router.delete("/{scan_id}")
def delete_scan(scan_id: int, db: Session = Depends(get_db)):
    scan = _stored_scan(db, scan_id)

    if not scan:
        raise HTTPException(
            status_code=404,
            detail="Scan not found"
        )

    filename = scan.image_path
    try:
        db.delete(scan)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(500, "Unable to delete scan") from None

    if (filename and re.fullmatch(r"[0-9a-f]{32}\.jpg", filename)
            and not db.query(Scan.id).filter(Scan.image_path == filename).first()):
        photo = image_service.UPLOAD_DIR / filename
        for path in (photo, photo.with_suffix(".cam.jpg")):
            try:
                path.unlink(missing_ok=True)
            except OSError:
                logging.getLogger(__name__).warning("File cleanup failed for scan %d", scan_id)

    return {"message": "Scan deleted successfully"}


@router.get("/{scan_id}/explanation")
def explanation(scan_id: int, db: Session = Depends(get_db)):
    from fastapi.responses import FileResponse
    from backend.app.services.image_service import UPLOAD_DIR
    scan = _stored_scan(db, scan_id)
    # Old or manually imported records must never select arbitrary filesystem paths.
    if (scan and scan.status == "completed" and scan.image_path
            and re.fullmatch(r"[0-9a-f]{32}\.jpg", scan.image_path)):
        path = (UPLOAD_DIR / scan.image_path).with_suffix(".cam.jpg")
        if not path.is_symlink() and path.is_file():
            return FileResponse(path)
    raise HTTPException(404, "Explanation unavailable")
