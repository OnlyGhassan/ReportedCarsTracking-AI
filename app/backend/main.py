import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .database import init_db
from .routers import auth, reports, tracking, cameras, ai, ui

app = FastAPI(
    title="Police Car Tracking System",
    version="1.0.0",
)

# CORS if you later build separate frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # adjust in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# # Mount static files (CSS)
# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# frontend_static_dir = os.path.join(BASE_DIR, "frontend", "static")
# if os.path.isdir(frontend_static_dir):
#     app.mount("/static", StaticFiles(directory=frontend_static_dir), name="static")



BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# رابط الـ static
frontend_static_dir = os.path.join(BASE_DIR, "..", "frontend", "static")
app.mount("/static", StaticFiles(directory=frontend_static_dir), name="static")

# Routers
app.include_router(auth.router)
app.include_router(reports.router)
app.include_router(cameras.router)
app.include_router(tracking.router)
app.include_router(ai.router)
app.include_router(ui.router)
app.include_router(auth.router, prefix="/auth")
app.include_router(reports.router, prefix="/reportsdb")


@app.on_event("startup")
def on_startup():
    # Create tables
    init_db()
