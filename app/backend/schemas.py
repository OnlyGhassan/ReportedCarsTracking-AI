from datetime import date, time, datetime
from typing import Optional, List

from pydantic import BaseModel, Field

from .models_reports import ReportStatus


# ===== Auth =====

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: Optional[str] = None


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)


class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="Password must be at least 6 characters")


class UserOut(UserBase):
    id: int

    class Config:
        orm_mode = True


# ===== Car & Owner =====

class CarOwnerBase(BaseModel):
    car_owner_ssn: str = Field(..., min_length=10, max_length=10)
    full_name: str
    phone_number: str = Field(..., min_length=10, max_length=10)
    birthdate: date


class CarOwnerCreate(CarOwnerBase):
    pass


class CarOwnerOut(CarOwnerBase):
    class Config:
        orm_mode = True


class CarBase(BaseModel):
    car_plate_id: str = Field(..., min_length=7, max_length=7)
    car_owner_ssn: str = Field(..., min_length=10, max_length=10)
    company: str
    model: str
    manufacturer_year: int
    color: str
    serial_number: str


class CarCreate(CarBase):
    pass


class CarOut(CarBase):
    owner: Optional[CarOwnerOut]

    class Config:
        orm_mode = True


# ===== Report =====

# class ReportBase(BaseModel):
#     car_plate_id: str = Field(..., min_length=7, max_length=7)
#     car_owner_ssn: str = Field(..., min_length=10, max_length=10)
#     description: Optional[str] = None
#     time: time
#     date: date
#     photo: Optional[str] = None
#     city: Optional[str] = None
#     status: ReportStatus = ReportStatus.PENDING
#     location: Optional[str] = None

# class ReportBase(BaseModel):
#     car_plate_id: str = Field(..., min_length=7, max_length=7, alias="car_plate")
#     car_owner_ssn: str = Field(..., min_length=10, max_length=10, alias="owner_id")
#     description: Optional[str] = None
#     time: time
#     date: date
#     photo: Optional[str] = None
#     city: Optional[str] = None
#     status: ReportStatus = ReportStatus.PENDING
#     location: Optional[str] = None

#     class Config:
#         allow_population_by_field_name = True

class ReportBase(BaseModel):
    car_plate_id: str
    car_owner_ssn: str
    date: date
    time: time
    city: str
    location: str
    description: str
    photo: Optional[str] = None
    status: ReportStatus = ReportStatus.PENDING


class ReportCreate(ReportBase):
    # status will always start as pending in normal case;
    # we allow to override if needed.
    pass


class ReportOut(ReportBase):
    report_id: int
    created_at: datetime

    class Config:
        orm_mode = True


# ===== Camera & Tracking =====

class CameraBase(BaseModel):
    coordinate: str
    city: str
    street_name: str


class CameraCreate(CameraBase):
    pass


class CameraOut(CameraBase):
    camera_id: int

    class Config:
        orm_mode = True


class TrackingBase(BaseModel):
    report_id: int
    camera_id: int
    photo: Optional[str] = None
    number_of_tracking: int
    time: time
    date: date


class TrackingOut(TrackingBase):
    id: int
    created_at: datetime
    camera: Optional[CameraOut]

    class Config:
        orm_mode = True


class TrackedReportOut(BaseModel):
    report_id: int
    car_plate_id: str
    tracking_records: List[TrackingOut] = []

    class Config:
        orm_mode = True


# ===== AI integration =====

class DetectionInput(BaseModel):
    """
    This is the payload the AI (or CSV processing script) will send.

    In the future you can easily change the producer (camera, CSV, etc.)
    as long as it sends this JSON to the API.
    """
    plate_number: str = Field(..., min_length=2)
    camera_id: int
    photo: Optional[str] = None  # could be file path, URL, etc
    timestamp: datetime  # we will split this into date & time in the DB


class DetectionResult(BaseModel):
    report_ids: List[int] = []
    created_tracking_records: int
