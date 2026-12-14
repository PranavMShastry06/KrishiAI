
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models.scan import Scan

router = APIRouter(
    prefix="/history",
    tags=["Scan History"]
)

@router.get("/")
def get_history(db: Session = Depends(get_db)):
    return db.query(Scan).order_by(
        Scan.created_at.desc()
    ).all()

@router.get("/{scan_id}")
def get_scan(scan_id: int, db: Session = Depends(get_db)):
    scan = db.query(Scan).filter(
        Scan.id == scan_id
    ).first()

    if not scan:
        raise HTTPException(
            status_code=404,
            detail="Scan not found"
        )

    return scan

@router.delete("/{scan_id}")
def delete_scan(scan_id: int, db: Session = Depends(get_db)):
    scan = db.query(Scan).filter(
        Scan.id == scan_id
    ).first()

    if not scan:
        raise HTTPException(
            status_code=404,
            detail="Scan not found"
        )

    db.delete(scan)
    db.commit()

    return {"message": "Scan deleted successfully"}
@router.get("/{scan_id}/explanation")
def explanation(scan_id: int, db: Session = Depends(get_db)):
    from fastapi.responses import FileResponse
    from backend.app.services.image_service import UPLOAD_DIR
    scan = db.get(Scan, scan_id)
    if scan and scan.status == "completed" and scan.image_path:
        path = (UPLOAD_DIR / scan.image_path).with_suffix(".cam.jpg")
        if path.is_file():
            return FileResponse(path)
    raise HTTPException(404, "Explanation unavailable")
