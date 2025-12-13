from datetime import date, time, datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Date,
    Time,
    ForeignKey,
    UniqueConstraint,
    DateTime,
)
from sqlalchemy.orm import relationship

from .database import TrackingBase


class CameraInfo(TrackingBase):
    __tablename__ = "camera_info"

    camera_id = Column(Integer, primary_key=True, autoincrement=True)
    coordinate = Column(String(100), nullable=False)
    city = Column(String(100), nullable=False)
    street_name = Column(String(200), nullable=False)

    tracking_records = relationship("Tracking", back_populates="camera")


class TrackedReport(TrackingBase):
    """
    Each reportID from reportsDB that has been detected at least once.
    report_id is PK and equals reportInfo.report_id from reportsDB.
    """
    __tablename__ = "tracked_report"

    report_id = Column(Integer, primary_key=True, nullable=False)
    car_plate_id = Column(String(7), nullable=False, index=True)

    tracking_records = relationship("Tracking", back_populates="tracked_report")


class Tracking(TrackingBase):
    __tablename__ = "tracking"

    id = Column(Integer, primary_key=True, autoincrement=True)

    report_id = Column(
        Integer,
        ForeignKey("tracked_report.report_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    camera_id = Column(
        Integer,
        ForeignKey("camera_info.camera_id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    photo = Column(Text, nullable=True)
    number_of_tracking = Column(Integer, nullable=False)  # starts at 1 for each report
    time = Column(Time, nullable=False)
    date = Column(Date, nullable=False)

    created_at = Column(DateTime, nullable=False)

    tracked_report = relationship("TrackedReport", back_populates="tracking_records")
    camera = relationship("CameraInfo", back_populates="tracking_records")

    # Ensure unique ordering per report if you want:
    __table_args__ = (
        UniqueConstraint(
            "report_id",
            "number_of_tracking",
            name="uq_tracking_report_number",
        ),
    )
