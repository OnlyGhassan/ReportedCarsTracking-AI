from datetime import date, time, datetime

from .database import ReportsSessionLocal, TrackingSessionLocal, init_db
from .models_reports import CarOwnerInfo, CarInfo, ReportInfo, ReportStatus, User
from .models_tracking import CameraInfo
from .security import get_password_hash


def seed():
    init_db()

    reports_db = ReportsSessionLocal()
    tracking_db = TrackingSessionLocal()

    try:
        # --- Users ---
        if not reports_db.query(User).first():
            user = User(
                username="officer1",
                hashed_password=get_password_hash("password123"),
            )
            reports_db.add(user)
            reports_db.commit()

        # --- Car owners ---
        if not reports_db.query(CarOwnerInfo).first():
            owner1 = CarOwnerInfo(
                car_owner_ssn="1234567890",
                full_name="Ali Mohammed",
                phone_number="0551234567",
                birthdate=date(1990, 5, 20),
            )
            owner2 = CarOwnerInfo(
                car_owner_ssn="0987654321",
                full_name="Sara Ahmed",
                phone_number="0557654321",
                birthdate=date(1988, 11, 2),
            )
            reports_db.add_all([owner1, owner2])
            reports_db.commit()

        # --- Cars ---
        if not reports_db.query(CarInfo).first():
            car1 = CarInfo(
                car_plate_id="ABC1234",
                car_owner_ssn="1234567890",
                company="Toyota",
                model="Camry",
                manufacturer_year=2020,
                color="White",
                serial_number="SN-T123",
            )
            car2 = CarInfo(
                car_plate_id="XYZ5678",
                car_owner_ssn="0987654321",
                company="Hyundai",
                model="Elantra",
                manufacturer_year=2019,
                color="Black",
                serial_number="SN-H567",
            )
            reports_db.add_all([car1, car2])
            reports_db.commit()

        # --- Reports ---
        if not reports_db.query(ReportInfo).first():
            r1 = ReportInfo(
                car_plate_id="ABC1234",
                car_owner_ssn="1234567890",
                description="Stolen vehicle reported.",
                time=time(10, 30),
                date=date(2025, 8, 10),
                photo=None,
                city="Riyadh",
                status=ReportStatus.PENDING,
                location="Near King Fahd Road",
                created_at=datetime.utcnow(),
            )
            r2 = ReportInfo(
                car_plate_id="XYZ5678",
                car_owner_ssn="0987654321",
                description="Wanted car for investigation.",
                time=time(14, 15),
                date=date(2025, 8, 12),
                photo=None,
                city="Jeddah",
                status=ReportStatus.PENDING,
                location="Corniche",
                created_at=datetime.utcnow(),
            )
            reports_db.add_all([r1, r2])
            reports_db.commit()

        # --- Cameras ---
        if not tracking_db.query(CameraInfo).first():
            c1 = CameraInfo(
                coordinate="24.7136,46.6753",  # Riyadh
                city="Riyadh",
                street_name="King Fahd Road",
            )
            c2 = CameraInfo(
                coordinate="21.4858,39.1925",  # Jeddah
                city="Jeddah",
                street_name="Corniche Road",
            )
            tracking_db.add_all([c1, c2])
            tracking_db.commit()

        print("Seeding completed.")
    finally:
        reports_db.close()
        tracking_db.close()


if __name__ == "__main__":
    seed()
