from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..deps import get_tracking_db, get_current_user
from ..models_tracking import Tracking, TrackedReport
from ..schemas import TrackingOut, TrackedReportOut

router = APIRouter(prefix="/trackreportsdb", tags=["trackReportsDB - tracking"])


@router.get("/tracked-reports", response_model=List[TrackedReportOut])
def list_tracked_reports(
    db: Session = Depends(get_tracking_db),
    user=Depends(get_current_user),
):
    """
    List all tracked reports with their tracking records.
    """
    tracked = db.query(TrackedReport).all()
    return tracked


@router.get("/tracked-reports/{report_id}", response_model=TrackedReportOut)
def get_tracked_report(
    report_id: int,
    db: Session = Depends(get_tracking_db),
    user=Depends(get_current_user),
):
    tracked = db.query(TrackedReport).filter(
        TrackedReport.report_id == report_id
    ).first()
    if not tracked:
        raise HTTPException(status_code=404, detail="Tracked report not found.")
    return tracked


@router.get("/tracking/report/{report_id}", response_model=List[TrackingOut])
def list_tracking_for_report(
    report_id: int,
    db: Session = Depends(get_tracking_db),
    user=Depends(get_current_user),
):
    """
    List tracking records (table) for given report_id.
    Used by frontend when clicking a report with status != pending.
    """
    records = (
        db.query(Tracking)
        .filter(Tracking.report_id == report_id)
        .order_by(Tracking.number_of_tracking.asc())
        .all()
    )
    return records
