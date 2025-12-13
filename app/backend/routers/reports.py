from datetime import date, datetime
from typing import List, Optional
from fastapi import Request
import traceback
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates


from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..deps import get_reports_db, get_current_user
from ..models_reports import CarInfo, CarOwnerInfo, ReportInfo, ReportStatus
from ..schemas import (
    CarOwnerCreate,
    CarOwnerOut,
    CarCreate,
    CarOut,
    ReportCreate,
    ReportOut,
)

router = APIRouter(prefix="/reportsdb", tags=["reportsDB"])


# === CarOwnerInfo endpoints (backend-only for testing) ===

@router.post("/owners", response_model=CarOwnerOut)
def create_car_owner(
    owner_in: CarOwnerCreate,
    db: Session = Depends(get_reports_db),
    user=Depends(get_current_user),
):
    existing = db.query(CarOwnerInfo).filter(
        CarOwnerInfo.car_owner_ssn == owner_in.car_owner_ssn
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Car owner with this SSN already exists.",
        )

    owner = CarOwnerInfo(**owner_in.dict())
    db.add(owner)
    db.commit()
    db.refresh(owner)
    return owner


# === CarInfo endpoints (backend-only for testing) ===

@router.post("/cars", response_model=CarOut)
def create_car(
    car_in: CarCreate,
    db: Session = Depends(get_reports_db),
    user=Depends(get_current_user),
):
    owner = db.query(CarOwnerInfo).filter(
        CarOwnerInfo.car_owner_ssn == car_in.car_owner_ssn
    ).first()
    if not owner:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Related CarOwnerInfo does not exist.",
        )

    existing = db.query(CarInfo).filter(
        CarInfo.car_plate_id == car_in.car_plate_id
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Car with this plate ID already exists.",
        )

    car = CarInfo(**car_in.dict())
    db.add(car)
    db.commit()
    db.refresh(car)
    # lazy owner load
    return car


# === ReportInfo endpoints ===

# @router.post("/reports", response_model=ReportOut, status_code=status.HTTP_201_CREATED)
# def create_report(
#     report_in: ReportCreate,
#     db: Session = Depends(get_reports_db),
#     user=Depends(get_current_user),
# ):
#     """
#     Create a new report.
#     - Must have existing CarInfo & CarOwnerInfo.
#     - If not, raise an exception (400).
#     """
#     car = db.query(CarInfo).filter(
#         CarInfo.car_plate_id == report_in.car_plate_id
#     ).first()
#     if not car:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="CarInfo with this car_plate_id does not exist.",
#         )

#     owner = db.query(CarOwnerInfo).filter(
#         CarOwnerInfo.car_owner_ssn == report_in.car_owner_ssn
#     ).first()
#     if not owner:
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="CarOwnerInfo with this carOwnerSSN does not exist.",
#         )
    
#     report_datetime = datetime.strptime(f"{report_in.date} {report_in.time}", "%Y-%m-%d %H:%M")

#     report = ReportInfo(
#         # car_plate_id=report_in.car_plate_id,
#         # car_owner_ssn=report_in.car_owner_ssn,
#         # description=report_in.description,
#         # time=report_in.time,
#         # date=report_in.date,
#         # photo=report_in.photo,
#         # city=report_in.city,
#         # status=report_in.status,
#         # location=report_in.location,
#         # created_at=datetime.utcnow(),
#         ############
#         # car_plate_id=report_in.car_plate_id,
#         # car_owner_ssn=report_in.car_owner_ssn,
#         # report_time=report_datetime,
#         # city=report_in.city,
#         # location=report_in.location,
#         # description=report_in.description,
#         # photo_base64=report_in.photo
#         car_plate_id=report_in.car_plate_id,
#         car_owner_ssn=report_in.car_owner_ssn,
#         report_time=report_datetime,
#         city=report_in.city,
#         location=report_in.location,
#         description=report_in.description,
#         photo_base64=report_in.photo,
#         created_at=datetime.utcnow()

#     )
#     db.add(report)
#     db.commit()
#     db.refresh(report)
#     return report

# @router.post("/reports", response_model=ReportOut, status_code=status.HTTP_201_CREATED)
# def create_report(
#     request: Request,
#     report_in: ReportCreate,
#     db: Session = Depends(get_reports_db),
#     user=Depends(get_current_user),
# ):
#     # 1) basic entry log
#     print("create_report: ENTER")
#     try:
#         # 2) Print raw headers (authorization, content-type)
#         try:
#             auth_header = request.headers.get("authorization")
#             print("create_report: Authorization header:", auth_header)
#         except Exception as e:
#             print("create_report: failed to read headers:", e)

#         # 3) Print the Pydantic model contents
#         try:
#             print("create_report: report_in (dict):", report_in.dict())
#         except Exception as e:
#             print("create_report: couldn't .dict() report_in:", e)

#         # 4) Print user from dependency
#         print("create_report: current_user object:", getattr(user, "username", str(user)))

#         # 5) Print DB session info
#         print("create_report: db session:", db)

#         # 6) Query car
#         car = db.query(CarInfo).filter(CarInfo.car_plate_id == report_in.car_plate_id).first()
#         print("create_report: car query result:", car)

#         if not car:
#             print("create_report: car NOT found for plate:", report_in.car_plate_id)
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail="CarInfo with this car_plate_id does not exist.",
#             )

#         # 7) Query owner
#         owner = db.query(CarOwnerInfo).filter(
#             CarOwnerInfo.car_owner_ssn == report_in.car_owner_ssn
#         ).first()
#         print("create_report: owner query result:", owner)

#         if not owner:
#             print("create_report: owner NOT found for ssn:", report_in.car_owner_ssn)
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail="CarOwnerInfo with this carOwnerSSN does not exist.",
#             )

#         # 8) Convert date+time -> datetime
#         print("create_report: raw date value:", report_in.date, "raw time:", report_in.time)
#         try:
#             # if report_in.date is a date object and report_in.time is time object,
#             # we convert safely:
#             if hasattr(report_in, "date") and hasattr(report_in, "time"):
#                 # robust conversion: if they are already date/time/datetime objects, handle them
#                 dt_date = report_in.date
#                 dt_time = report_in.time
#                 # Build datetime safely
#                 report_datetime = datetime.combine(dt_date, dt_time) if hasattr(datetime, "combine") else datetime.strptime(f"{dt_date} {dt_time}", "%Y-%m-%d %H:%M")
#             else:
#                 # fallback to string parsing
#                 report_datetime = datetime.strptime(f"{report_in.date} {report_in.time}", "%Y-%m-%d %H:%M")
#             print("create_report: parsed report_datetime:", report_datetime)
#         except Exception as e:
#             print("create_report: error parsing datetime:", e)
#             # Provide more info for debugging
#             traceback.print_exc()
#             raise HTTPException(status_code=400, detail=f"Datetime parsing error: {e}")

#         # 9) Construct ReportInfo
#         try:
#             report = ReportInfo(
#                 car_plate_id=report_in.car_plate_id,
#                 car_owner_ssn=report_in.car_owner_ssn,
#                 report_time=report_datetime,
#                 city=report_in.city,
#                 location=report_in.location,
#                 description=report_in.description,
#                 photo_base64=report_in.photo,
#                 created_at=datetime.utcnow()
#             )
#             print("create_report: ReportInfo constructed (not yet added):", report)
#             # optionally print all attributes:
#             for col in ["car_plate_id", "car_owner_ssn", "report_time", "city", "location", "description", "photo_base64"]:
#                 print(f"create_report: report.{col} =", getattr(report, col, None))
#         except Exception as e:
#             print("create_report: error constructing ReportInfo:", e)
#             traceback.print_exc()
#             raise

#         # 10) Add and commit
#         try:
#             db.add(report)
#             print("create_report: added to session, committing...")
#             db.commit()
#             print("create_report: commit succeeded")
#             db.refresh(report)
#             print("create_report: refreshed report from DB, id:", getattr(report, "report_id", None))
#         except Exception as e:
#             print("create_report: DB commit error:", e)
#             traceback.print_exc()
#             # try to rollback to keep session clean
#             try:
#                 db.rollback()
#                 print("create_report: rolled back session after error")
#             except Exception as e2:
#                 print("create_report: rollback also failed:", e2)
#             raise HTTPException(status_code=500, detail="DB commit failed: " + str(e))

#         print("create_report: END - returning report id:", getattr(report, "report_id", None))
#         return report

#     except HTTPException:
#         # re-raise HTTP exceptions unchanged (they are expected)
#         raise
#     except Exception as e:
#         print("create_report: UNHANDLED EXCEPTION:", e)
#         traceback.print_exc()
#         raise HTTPException(status_code=500, detail="Internal server error (see server logs).")

@router.post("/reports", response_model=ReportOut, status_code=status.HTTP_201_CREATED)
def create_report(
    request: Request,
    report_in: ReportCreate,
    db: Session = Depends(get_reports_db),
    # user: User = Depends(get_current_user),
    user=Depends(get_current_user),
):
    """
    Debugged create_report:
    - prints request info, parsed payload, queries, constructed object
    - inserts into DB and prints commit/rollback results
    """

    print("\n==================== create_report CALLED ====================")

    # --- incoming request & auth header (safe to print token for debug, remove later) ---
    try:
        auth_header = request.headers.get("authorization")
        print("create_report: Authorization header:", auth_header)
    except Exception as e:
        print("create_report: could not read request headers:", e)

    # --- pydantic-parsed payload ---
    try:
        print("create_report: report_in (dict):", report_in.dict())
    except Exception as e:
        print("create_report: failed to .dict() report_in:", e)

    # --- current user from dependency ---
    try:
        print("create_report: current_user object:", getattr(user, "username", str(user)))
    except Exception as e:
        print("create_report: error printing user:", e)

    print("create_report: db session:", db)

    # --- 1) lookup car ---
    try:
        car = db.query(CarInfo).filter(CarInfo.car_plate_id == report_in.car_plate_id).first()
        print("create_report: car query result:", car)
        if not car:
            print("create_report: car NOT found for plate:", report_in.car_plate_id)
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="CarInfo with this car_plate_id does not exist.")
    except HTTPException:
        raise
    except Exception as e:
        print("create_report: unexpected error during car query:", e)
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal error during car lookup.")

    # --- 2) lookup owner ---
    try:
        owner = db.query(CarOwnerInfo).filter(
            CarOwnerInfo.car_owner_ssn == report_in.car_owner_ssn
        ).first()
        print("create_report: owner query result:", owner)
        if not owner:
            print("create_report: owner NOT found for ssn:", report_in.car_owner_ssn)
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="CarOwnerInfo with this carOwnerSSN does not exist.")
    except HTTPException:
        raise
    except Exception as e:
        print("create_report: unexpected error during owner query:", e)
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal error during owner lookup.")

    # --- 3) show raw date/time values and convert if needed ---
    try:
        print("create_report: raw date value:", report_in.date, "raw time:", report_in.time)
        # report_in.date is a date object, report_in.time is a time object per your schema.
        # We store them directly in the model fields 'date' and 'time'.
        report_date = report_in.date
        report_time = report_in.time
    except Exception as e:
        print("create_report: error accessing date/time fields:", e)
        traceback.print_exc()
        raise HTTPException(status_code=400, detail=f"Invalid date/time: {e}")

    # --- 4) construct the ReportInfo object (use the actual column names: date, time) ---
    try:
        report = ReportInfo(
            car_plate_id=report_in.car_plate_id,
            car_owner_ssn=report_in.car_owner_ssn,
            date=report_date,
            time=report_time,
            city=report_in.city,
            location=report_in.location,
            description=report_in.description,
            photo=report_in.photo,
            status=ReportStatus.PENDING ,
            created_at=datetime.utcnow(),
        )
        print("create_report: ReportInfo constructed (not yet in session):")
        for k in ["car_plate_id", "car_owner_ssn", "date", "time", "city", "location", "description", "photo"]:
            print(f"  - {k} =", getattr(report, k, None))
    except Exception as e:
        print("create_report: error constructing ReportInfo:", e)
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error constructing ReportInfo: {e}")

    # --- 5) add & commit with robust error handling ---
    try:
        db.add(report)
        print("create_report: added to session, about to commit...")
        db.commit()
        print("create_report: commit succeeded")
        db.refresh(report)
        print("create_report: refreshed report from DB, report_id:", getattr(report, "report_id", None))
    except Exception as e:
        print("create_report: DB commit error:", e)
        traceback.print_exc()
        try:
            db.rollback()
            print("create_report: rolled back session after commit error")
        except Exception as e2:
            print("create_report: rollback also failed:", e2)
            traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"DB commit failed: {e}")

    print("create_report: END - returning report id:", getattr(report, "report_id", None))
    print("================================================================\n")
    return report




@router.get("/reports", response_model=List[ReportOut])
def list_reports(
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    city: Optional[str] = Query(None),
    status_filter: Optional[ReportStatus] = Query(
        None, alias="status"
    ),  # ?status=pending
    db: Session = Depends(get_reports_db),
    user=Depends(get_current_user),
):
    """
    List reports with filters:
    - by period of time (from_date, to_date)
    - by city
    - by status
    Used by the frontend table.
    """
    q = db.query(ReportInfo)

    if from_date:
        q = q.filter(ReportInfo.date >= from_date)
    if to_date:
        q = q.filter(ReportInfo.date <= to_date)
    if city:
        q = q.filter(ReportInfo.city == city)
    if status_filter:
        q = q.filter(ReportInfo.status == status_filter)

    q = q.order_by(ReportInfo.date.desc(), ReportInfo.time.desc())

    return q.all()

@router.get("/reports/counts")
def get_report_counts(
    db: Session = Depends(get_reports_db),
    current_user=Depends(get_current_user)
):
    total = db.query(ReportInfo).count()
    closed = db.query(ReportInfo).filter(ReportInfo.status == ReportStatus.CLOSED).count()
    active = db.query(ReportInfo).filter(ReportInfo.status == ReportStatus.IN_TRACKING).count()

    return {"total": total, "closed": closed, "active": active}

@router.get("/reports/{report_id}", response_model=ReportOut)
def get_report(
    report_id: int,
    db: Session = Depends(get_reports_db),
    user=Depends(get_current_user),
):
    report = db.query(ReportInfo).filter(ReportInfo.report_id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found.")
    return report


@router.post("/reports/{report_id}/close", response_model=ReportOut)
def close_report(
    report_id: int,
    db: Session = Depends(get_reports_db),
    user=Depends(get_current_user),
):
    """
    Change status to 'closed' only.
    """
    report = db.query(ReportInfo).filter(ReportInfo.report_id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found.")

    report.status = ReportStatus.CLOSED
    db.commit()
    db.refresh(report)
    return report

# @router.get("/reports/{report_id}/details", response_class=HTMLResponse)
# def report_details_page(report_id: int):
#     try:
#         with open("app/frontend/details.html", "r", encoding="utf-8") as f:
#             html_content = f.read()
#         return HTMLResponse(content=html_content)
#     except FileNotFoundError:
#         raise HTTPException(status_code=404, detail="details.html not found")

# Set templates folder correctly
templates = Jinja2Templates(directory="app/frontend/templates")

# @router.get("/reports/{report_id}/details", response_class=HTMLResponse)
# def report_details_page(request: Request, report_id: int):
#     """
#     Serve details.html and pass report_id to the template
#     """
#     return templates.TemplateResponse(
#         "details.html",
#         {
#             "request": request,
#             "report_id": report_id
#         }
#     )

@router.get("/reports/{report_id}/details", response_class=HTMLResponse)
def report_details_page(request: Request, report_id: int, db: Session = Depends(get_reports_db)):
    """
    Serve details.html and pass the report object to the template
    """
    report = db.query(ReportInfo).filter(ReportInfo.report_id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    return templates.TemplateResponse(
        "details.html",
        {
            "request": request,
            "report": report
        }
    )



@router.get("/reports/{report_id}")
def get_single_report(report_id: int, db: Session = Depends(get_reports_db)):
    report = db.query(ReportInfo).filter(ReportInfo.report_id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report

# @router.get("/reports/counts")
# def get_report_counts(db: Session = Depends(get_reports_db)):
#     total_reports = db.query(ReportInfo).count()
#     closed_reports = db.query(ReportInfo).filter(ReportInfo.status == "Closed").count()
#     active_reports = db.query(ReportInfo).filter(ReportInfo.status == "In tracking").count()
    
#     return {
#         "total": total_reports,
#         "closed": closed_reports,
#         "active": active_reports
#     }


# @router.get("/reports/counts")
# def get_report_counts(db: Session = Depends(get_reports_db)):
#     total = db.query(ReportInfo).count()
#     closed = db.query(ReportInfo).filter(ReportInfo.status == ReportStatus.CLOSED).count()
#     active = db.query(ReportInfo).filter(ReportInfo.status == ReportStatus.IN_TRACKING).count()
#     return {"total": total, "closed": closed, "active": active}


# @router.get("/reports/counts")
# def get_report_counts(
#     db: Session = Depends(get_reports_db),
#     current_user= Depends(get_current_user)  # requires valid token
# ):
#     total = db.query(ReportInfo).count()
#     closed = db.query(ReportInfo).filter(ReportInfo.status == ReportStatus.CLOSED).count()
#     active = db.query(ReportInfo).filter(ReportInfo.status == ReportStatus.IN_TRACKING).count()
#     return {"total": total, "closed": closed, "active": active}


# @router.get("/reports/counts")
# def get_report_counts(
#     db: Session = Depends(get_reports_db),
#     current_user = Depends(get_current_user)  # Make sure this works
# ):
#     total = db.query(ReportInfo).count()
#     closed = db.query(ReportInfo).filter(ReportInfo.status == ReportStatus.CLOSED).count()
#     active = db.query(ReportInfo).filter(ReportInfo.status == ReportStatus.IN_TRACKING).count()
#     return {"total": total, "closed": closed, "active": active}

# @router.get("/reports/counts")
# def get_report_counts(
#     db: Session = Depends(get_reports_db),
#     current_user=Depends(get_current_user)
# ):
#     """
#     Returns counts for all reports, closed reports, and active reports.
#     """
#     total = db.query(ReportInfo).count()
#     closed = db.query(ReportInfo).filter(ReportInfo.status == ReportStatus.CLOSED).count()
#     active = db.query(ReportInfo).filter(ReportInfo.status == ReportStatus.IN_TRACKING).count()

#     return {"total": total, "closed": closed, "active": active}

