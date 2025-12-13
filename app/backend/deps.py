from typing import Generator

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from .database import ReportsSessionLocal, TrackingSessionLocal
from .models_reports import User
from .schemas import TokenData
from .security import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# === DB session dependencies ===

# def get_reports_db() -> Generator[Session, None, None]:
#     db = ReportsSessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()

def get_reports_db():
    db = ReportsSessionLocal()
    try:
        print("get_reports_db: opened session", db)
        yield db
    finally:
        print("get_reports_db: closing session", db)
        db.close()
        print("get_reports_db: session closed")

def get_tracking_db() -> Generator[Session, None, None]:
    db = TrackingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# === Auth dependency ===

# def get_current_user(
#     token: str = Depends(oauth2_scheme),
#     db: Session = Depends(get_reports_db),
# ) -> User:
#     """Return current authenticated user, or raise 401."""
#     credentials_exception = HTTPException(
#         status_code=status.HTTP_401_UNAUTHORIZED,
#         detail="Could not validate credentials.",
#         headers={"WWW-Authenticate": "Bearer"},
#     )

#     payload = decode_access_token(token)
#     if payload is None:
#         raise credentials_exception

#     username: str = payload.get("sub")
#     if username is None:
#         raise credentials_exception

#     token_data = TokenData(username=username)

#     user = db.query(User).filter(User.username == token_data.username).first()
#     if user is None:
#         raise credentials_exception

#     return user


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_reports_db),
) -> User:
    """Return current authenticated user, or raise 401."""

    print("\n==================== get_current_user CALLED ====================")

    # 1. Print the incoming token
    print("🔹 Step 1: Raw Bearer Token received:", token)

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # 2. Decode token
    print("🔹 Step 2: Decoding access token...")
    payload = decode_access_token(token)

    # 3. Print the decoded payload
    print("🔹 Step 3: Decoded payload:", payload)

    if payload is None:
        print("❌ ERROR: Payload is None (token decoding failed)")
        raise credentials_exception

    # 4. Extract username
    username: str = payload.get("sub")
    print("🔹 Step 4: Username extracted from payload:", username)

    if username is None:
        print("❌ ERROR: username=None in token payload")
        raise credentials_exception

    token_data = TokenData(username=username)
    print("🔹 Step 5: TokenData created:", token_data)

    # 5. Query the DB
    print("🔹 Step 6: Querying DB for user:", token_data.username)
    user = db.query(User).filter(User.username == token_data.username).first()

    print("🔹 Step 7: Query result user:", user)

    if user is None:
        print("❌ ERROR: User does not exist in DB")
        raise credentials_exception

    print("✅ SUCCESS: Authenticated user:", user.username)
    print("================================================================\n")

    return user
