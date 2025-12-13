from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from .settings import get_settings

settings = get_settings()

# === Reports DB (reportsDB) ===
reports_engine = create_engine(settings.REPORTS_DATABASE_URL, echo=True, future=True)
ReportsSessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=reports_engine
)
ReportsBase = declarative_base()

# === Track Reports DB (trackReportsDB) ===
tracking_engine = create_engine(settings.TRACKING_DATABASE_URL, echo=True, future=True)
TrackingSessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=tracking_engine
)
TrackingBase = declarative_base()

print("database.py: REPORTS_DATABASE_URL =", settings.REPORTS_DATABASE_URL)
print("database.py: TRACKING_DATABASE_URL =", settings.TRACKING_DATABASE_URL)

def init_db() -> None:
    """
    Create all tables in both databases.
    Call this once at startup.
    """
    from . import models_reports, models_tracking  # noqa: F401

    ReportsBase.metadata.create_all(bind=reports_engine)
    TrackingBase.metadata.create_all(bind=tracking_engine)
