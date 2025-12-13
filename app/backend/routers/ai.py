from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..deps import get_reports_db, get_tracking_db, get_current_user
from ..models_reports import ReportInfo, CarInfo, ReportStatus
from ..models_tracking import Tracking, TrackedReport, CameraInfo
from ..schemas import DetectionInput, DetectionResult

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/detections", response_model=DetectionResult, status_code=status.HTTP_201_CREATED)
def process_detection(
    detection: DetectionInput,
    reports_db: Session = Depends(get_reports_db),
    tracking_db: Session = Depends(get_tracking_db),
    user=Depends(get_current_user),
):
    """
    This endpoint is called by the AI plate-recognition pipeline.

    It expects:
    - plate_number: read from the image (string, English part of Saudi plate).
    - camera_id: the camera that saw the car.
    - photo: optional reference (path/URL).
    - timestamp: when the frame was captured.

    Logic:
    - Find reports in reportsDB where car_plate_id matches plate_number
      AND status is 'pending' or 'In tracking'.
    - For each such report:
        * If report_id not in tracked_report:
              - Add TrackedReport + Tracking(number_of_tracking=1)
              - Update reportInfo.status -> 'In tracking'
        * Else:
              - Add Tracking with number_of_tracking = last + 1
    """
    normalized_plate = detection.plate_number.strip().upper()

    # Ensure camera exists
    camera = tracking_db.query(CameraInfo).filter(
        CameraInfo.camera_id == detection.camera_id
    ).first()
    if not camera:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CameraID does not exist in cameraInfo.",
        )

    # Check car exists in CarInfo just for sanity (optional)
    car = reports_db.query(CarInfo).filter(
        CarInfo.car_plate_id == normalized_plate
    ).first()
    if not car:
        # If no car, simply ignore this detection (or return 204)
        # Here we'll just say nothing created.
        return DetectionResult(report_ids=[], created_tracking_records=0)

    # Find all open reports for this car
    open_reports = (
        reports_db.query(ReportInfo)
        .filter(
            ReportInfo.car_plate_id == normalized_plate,
            ReportInfo.status.in_([ReportStatus.PENDING, ReportStatus.IN_TRACKING]),
        )
        .all()
    )

    if not open_reports:
        # Car exists in system but no active report
        return DetectionResult(report_ids=[], created_tracking_records=0)

    created_count = 0
    associated_report_ids = []

    dt = detection.timestamp
    d = dt.date()
    t = dt.time()

    for report in open_reports:
        associated_report_ids.append(report.report_id)

        # Check if report already tracked
        tracked = tracking_db.query(TrackedReport).filter(
            TrackedReport.report_id == report.report_id
        ).first()

        if tracked is None:
            # ---- First case: new tracked report ----
            tracked = TrackedReport(
                report_id=report.report_id,
                car_plate_id=normalized_plate,
            )
            tracking_db.add(tracked)
            tracking_db.flush()  # assign PK if needed

            tracking_record = Tracking(
                report_id=tracked.report_id,
                camera_id=detection.camera_id,
                photo=detection.photo,
                number_of_tracking=1,
                time=t,
                date=d,
                created_at=datetime.utcnow(),
            )
            tracking_db.add(tracking_record)
            created_count += 1

            # Update report status to "In tracking"
            report.status = ReportStatus.IN_TRACKING
            reports_db.add(report)

        else:
            # ---- Second case: already tracked, add new tracking ----
            last_number = (
                tracking_db.query(func.max(Tracking.number_of_tracking))
                .filter(Tracking.report_id == report.report_id)
                .scalar()
            )
            next_number = (last_number or 0) + 1

            tracking_record = Tracking(
                report_id=tracked.report_id,
                camera_id=detection.camera_id,
                photo=detection.photo,
                number_of_tracking=next_number,
                time=t,
                date=d,
                created_at=datetime.utcnow(),
            )
            tracking_db.add(tracking_record)
            created_count += 1

    # Commit both DBs
    tracking_db.commit()
    reports_db.commit()

    return DetectionResult(
        report_ids=associated_report_ids,
        created_tracking_records=created_count,
    )
