from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import List
from fastapi.responses import FileResponse
import os


from ..deps import get_reports_db, get_tracking_db, get_current_user
from ..models_reports import ReportInfo
from ..models_tracking import Tracking

router = APIRouter(tags=["UI"])

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEMPLATES_DIR = os.path.join(BASE_DIR, "frontend", "templates")
templates = Jinja2Templates(directory="app/frontend/templates")

def serve_html(filename: str):
    file_path = os.path.join(TEMPLATES_DIR, filename)
    if not os.path.exists(file_path):
        raise RuntimeError(f"HTML file not found: {file_path}")
    return FileResponse(file_path)

@router.get("/")
def index():
    return serve_html("index.html")

@router.get("/login")
def login():
    return serve_html("login.html")

@router.get("/reports/{report_id}/tracking")
def report_details(request: Request, report_id: int):
    return templates.TemplateResponse("details.html", {
        "request": request,
        "report_id": report_id
    })

# @router.get("/reports/{report_id}/tracking")
# def report_details(request: Request, report_id: int,
#                    reports_db: Session = Depends(get_reports_db),
#                    tracking_db: Session = Depends(get_tracking_db),
#                    user=Depends(get_current_user)):
#     report = reports_db.query(ReportInfo).filter(ReportInfo.report_id == report_id).first()
#     if not report:
#         raise HTTPException(status_code=404, detail="Report not found")
    
#     tracking_entries: List[Tracking] = tracking_db.query(Tracking)\
#         .filter(Tracking.report_id == report_id)\
#         .order_by(Tracking.number_of_tracking.asc())\
#         .all()

#     return templates.TemplateResponse("details.html", {
#         "request": request,
#         "report": report,
#         "tracking_entries": tracking_entries
#     })
# @router.get("/reports/{report_id}/tracking", response_class=FileResponse)
# def ui_tracking_for_report(
#     report_id: int,
#     request: Request,
#     reports_db: Session = Depends(get_reports_db),
#     tracking_db: Session = Depends(get_tracking_db),
#     user=Depends(get_current_user),
# ):
#     report = reports_db.query(ReportInfo).filter(
#         ReportInfo.report_id == report_id
#     ).first()
#     if not report:
#         raise HTTPException(status_code=404, detail="Report not found.")

# from fastapi import APIRouter
# from fastapi.responses import FileResponse
# import os

# router = APIRouter(tags=["UI"])

# # app/backend/routers/ui.py
# # ⬆️ نحتاج نطلع لـ app ثم frontend/templates

# BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# TEMPLATES_DIR = os.path.join(BASE_DIR, "frontend", "templates")

# def serve_html(filename: str):
#     file_path = os.path.join(TEMPLATES_DIR, filename)
#     if not os.path.exists(file_path):
#         raise RuntimeError(f"HTML file not found: {file_path}")
#     return FileResponse(file_path)

# @router.get("/")
# def index():
#     return serve_html("index.html")

# @router.get("/login")
# def login():
#     return serve_html("login.html")







# from datetime import date
# from typing import Optional
# from fastapi import APIRouter, Depends, Request, Query
# from fastapi.responses import HTMLResponse
# from fastapi.templating import Jinja2Templates
# from sqlalchemy.orm import Session

# from ..deps import get_reports_db, get_tracking_db, get_current_user
# from ..models_reports import ReportInfo, ReportStatus
# from ..models_tracking import Tracking
# import os

# # templates directory: app/frontend/templates
# BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "frontend", "templates"))

# router = APIRouter(prefix="/ui", tags=["ui"])


# # ---- INDEX / REPORTS ----
# @router.get("/reports", response_class=HTMLResponse)
# def ui_reports(
#     request: Request,
#     from_date: Optional[date] = Query(None),
#     to_date: Optional[date] = Query(None),
#     city: Optional[str] = Query(None),
#     status_filter: Optional[ReportStatus] = Query(None, alias="status"),
#     db: Session = Depends(get_reports_db),
#     user=Depends(get_current_user),
# ):
#     q = db.query(ReportInfo)
#     if from_date:
#         q = q.filter(ReportInfo.date >= from_date)
#     if to_date:
#         q = q.filter(ReportInfo.date <= to_date)
#     if city:
#         q = q.filter(ReportInfo.city == city)
#     if status_filter:
#         q = q.filter(ReportInfo.status == status_filter)

#     reports = q.order_by(ReportInfo.date.desc(), ReportInfo.time.desc()).all()

#     # Distinct cities for filter dropdown
#     cities = [c[0] for c in db.query(ReportInfo.city).distinct() if c[0]]

#     # Use index.html directly
#     return templates.TemplateResponse(
#         "index.html",
#         {
#             "request": request,
#             "reports": reports,
#             "cities": cities,
#             "from_date": from_date,
#             "to_date": to_date,
#             "status_filter": status_filter.value if status_filter else "",
#             "city_filter": city or "",
#         },
#     )


# # ---- DETAILS / TRACKING ----
# @router.get("/reports/{report_id}/tracking", response_class=HTMLResponse)
# def ui_tracking_for_report(
#     report_id: int,
#     request: Request,
#     reports_db: Session = Depends(get_reports_db),
#     tracking_db: Session = Depends(get_tracking_db),
#     user=Depends(get_current_user),
# ):
#     report = reports_db.query(ReportInfo).filter(ReportInfo.id == report_id).first()
#     if not report:
#         raise HTTPException(status_code=404, detail="Report not found")

#     tracking_entries = tracking_db.query(Tracking).filter(Tracking.report_id == report_id).all()

#     # Use details.html directly
#     return templates.TemplateResponse(
#         "details.html",
#         {
#             "request": request,
#             "report": report,
#             "tracking_entries": tracking_entries,
#         },
#     )

# @router.get("/report/{report_id}", response_class=HTMLResponse)
# def report_details(
#     request: Request,
#     report_id: int,
#     db_reports=Depends(get_reports_db),
#     db_tracking=Depends(get_tracking_db)
# ):
#     report = get_report_with_relations(report_id, db_reports)
#     tracking_entries = get_tracking_for_report(report_id, db_tracking)

#     return templates.TemplateResponse(
#         "details.html",
#         {
#             "request": request,
#             "report": report,
#             "tracking_entries": tracking_entries,
#         }
#     )









# from datetime import date
# from typing import Optional, List

# from fastapi import APIRouter, Depends, Request, Query, HTTPException
# from fastapi.responses import HTMLResponse
# from fastapi.templating import Jinja2Templates
# from sqlalchemy.orm import Session

# from ..deps import get_reports_db, get_tracking_db, get_current_user
# from ..models_reports import ReportInfo, ReportStatus
# from ..models_tracking import Tracking
# import os

# # templates directory: app/frontend/templates
# BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "frontend", "templates"))

# router = APIRouter(prefix="/ui", tags=["ui"])


# @router.get("/reports", response_class=HTMLResponse)
# def ui_reports(
#     request: Request,
#     from_date: Optional[date] = Query(None),
#     to_date: Optional[date] = Query(None),
#     city: Optional[str] = Query(None),
#     status_filter: Optional[ReportStatus] = Query(None, alias="status"),
#     db: Session = Depends(get_reports_db),
#     user=Depends(get_current_user),
# ):
#     q = db.query(ReportInfo)
#     if from_date:
#         q = q.filter(ReportInfo.date >= from_date)
#     if to_date:
#         q = q.filter(ReportInfo.date <= to_date)
#     if city:
#         q = q.filter(ReportInfo.city == city)
#     if status_filter:
#         q = q.filter(ReportInfo.status == status_filter)

#     reports = q.order_by(ReportInfo.date.desc(), ReportInfo.time.desc()).all()

#     # Distinct cities for filter dropdown
#     cities = [c[0] for c in db.query(ReportInfo.city).distinct() if c[0]]

#     return templates.TemplateResponse(
#         "reports.html",
#         {
#             "request": request,
#             "reports": reports,
#             "cities": cities,
#             "from_date": from_date,
#             "to_date": to_date,
#             "status_filter": status_filter.value if status_filter else "",
#             "city_filter": city or "",
#         },
#     )


# @router.get("/reports/{report_id}/tracking", response_class=HTMLResponse)
# def ui_tracking_for_report(
#     report_id: int,
#     request: Request,
#     reports_db: Session = Depends(get_reports_db),
#     tracking_db: Session = Depends(get_tracking_db),
#     user=Depends(get_current_user),
# ):
#     report = reports_db.query(ReportInfo).filter(
#         ReportInfo.report_id == report_id
#     ).first()
#     if not report:
#         raise HTTPException(status_code=404, detail="Report not found.")

#     records: List[Tracking] = (
#         tracking_db.query(Tracking)
#         .filter(Tracking.report_id == report_id)
#         .order_by(Tracking.number_of_tracking.asc())
#         .all()
#     )

#     return templates.TemplateResponse(
#         "tracking.html",
#         {
#             "request": request,
#             "report": report,
#             "records": records,
#         },
#     )
