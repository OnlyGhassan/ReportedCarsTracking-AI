from datetime import date, datetime
from enum import Enum as PyEnum

from sqlalchemy import (
    Column,
    String,
    Integer,
    Date,
    Time,
    Text,
    Enum,
    ForeignKey,
    DateTime,
)
from sqlalchemy.orm import relationship

from .database import ReportsBase


# --- Auth user (all police users are same role) ---

class User(ReportsBase):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    hashed_password = Column(String(200), nullable=False)


# --- Core domain models ---

class ReportStatus(str, PyEnum):
    PENDING = "New"
    IN_TRACKING = "In tracking"
    CLOSED = "closed"


class CarOwnerInfo(ReportsBase):
    __tablename__ = "car_owner_info"

    # Saudi SSN: 10-digit string
    car_owner_ssn = Column(String(10), primary_key=True, nullable=False)
    full_name = Column(String(200), nullable=False)
    phone_number = Column(String(10), nullable=False)
    birthdate = Column(Date, nullable=False)

    cars = relationship("CarInfo", back_populates="owner")
    reports = relationship("ReportInfo", back_populates="owner")


class CarInfo(ReportsBase):
    __tablename__ = "car_info"

    # Plate ID: 7-digit string; make it PK and indexed for O(1)-ish lookups
    car_plate_id = Column(String(7), primary_key=True, nullable=False, index=True)

    car_owner_ssn = Column(
        String(10),
        ForeignKey("car_owner_info.car_owner_ssn", ondelete="RESTRICT"),
        nullable=False,
    )
    company = Column(String(100), nullable=False)
    model = Column(String(100), nullable=False)
    manufacturer_year = Column(Integer, nullable=False)
    color = Column(String(50), nullable=False)
    serial_number = Column(String(100), nullable=False)

    owner = relationship("CarOwnerInfo", back_populates="cars")
    reports = relationship("ReportInfo", back_populates="car")


class ReportInfo(ReportsBase):
    __tablename__ = "report_info"

    report_id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    car_plate_id = Column(
        String(7),
        ForeignKey("car_info.car_plate_id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    car_owner_ssn = Column(
        String(10),
        ForeignKey("car_owner_info.car_owner_ssn", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    description = Column(Text, nullable=True)
    time = Column(Time, nullable=False)
    date = Column(Date, nullable=False)
    photo = Column(Text, nullable=True)  # could store URL or file path
    city = Column(String(100), nullable=True)
    status = Column(Enum(ReportStatus), nullable=False, default=ReportStatus.PENDING)
    location = Column(String(200), nullable=True)

    created_at = Column(DateTime, nullable=False)

    car = relationship("CarInfo", back_populates="reports")
    owner = relationship("CarOwnerInfo", back_populates="reports")
