from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..deps import get_tracking_db, get_current_user
from ..models_tracking import CameraInfo
from ..schemas import CameraCreate, CameraOut

router = APIRouter(prefix="/trackreportsdb/cameras", tags=["trackReportsDB - cameras"])


@router.post("/", response_model=CameraOut, status_code=status.HTTP_201_CREATED)
def create_camera(
    camera_in: CameraCreate,
    db: Session = Depends(get_tracking_db),
    user=Depends(get_current_user),
):
    """
    Add camera records so tracking table can reference them.
    """
    camera = CameraInfo(
        coordinate=camera_in.coordinate,
        city=camera_in.city,
        street_name=camera_in.street_name,
    )
    db.add(camera)
    db.commit()
    db.refresh(camera)
    return camera


@router.get("/", response_model=List[CameraOut])
def list_cameras(
    db: Session = Depends(get_tracking_db),
    user=Depends(get_current_user),
):
    return db.query(CameraInfo).all()
