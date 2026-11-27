import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..security import get_current_user
from ..services.face_metrics import analyze_face

router = APIRouter(prefix="/scans", tags=["scans"])

UPLOAD_DIR = Path("uploads")
ALLOWED_TYPES = {"image/jpeg": ".jpg", "image/png": ".png"}
MAX_SIZE = 5 * 1024 * 1024  # 5 MB


@router.post("", response_model=schemas.ScanOut, status_code=201)
async def upload_scan(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    ext = ALLOWED_TYPES.get(file.content_type)
    if ext is None:
        raise HTTPException(400, "Only JPEG and PNG images are allowed")

    data = await file.read()
    if len(data) > MAX_SIZE:
        raise HTTPException(400, "File is too large (max 5 MB)")

    user_dir = UPLOAD_DIR / str(user.id)
    user_dir.mkdir(parents=True, exist_ok=True)
    path = user_dir / f"{uuid.uuid4().hex}{ext}"
    path.write_bytes(data)

    scan = models.Scan(user_id=user.id, image_path=str(path))
    db.add(scan)
    db.commit()
    db.refresh(scan)
    return scan


@router.get("", response_model=list[schemas.ScanOut])
def list_scans(
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    stmt = (
        select(models.Scan)
        .where(models.Scan.user_id == user.id)
        .order_by(models.Scan.created_at.desc())
    )
    return db.scalars(stmt).all()

@router.post("/{scan_id}/analyze", response_model=list[schemas.MetricOut])
def analyze_scan(
    scan_id: int,
    db: Session = Depends(get_db),
    user: models.User = Depends(get_current_user),
):
    scan = db.get(models.Scan, scan_id)
    # Return 404 for other users' scans too, so we don't reveal they exist
    if scan is None or scan.user_id != user.id:
        raise HTTPException(404, "Scan not found")
    
    values = analyze_face(scan.image_path)
    if values is None:
        raise HTTPException(422, "Face not found. Use a clear, front-facing photo.")

    # Remove old metrics so re-analyzing does not create duplicates
    for old in list(scan.metrics):
        db.delete(old)
    for name, value in values.items():
        db.add(models.Metric(scan_id=scan.id, name=name, value=value))
    db.commit()

    return db.scalars(select(models.Metric).where(models.Metric.scan_id == scan.id)).all()