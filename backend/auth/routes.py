import datetime
import logging
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import User
from backend.auth.security import (
    hash_password, verify_password,
    create_access_token, create_refresh_token, verify_token
)
from backend.auth.schemas import (
    UserRegisterRequest, UserRegisterResponse,
    UserLoginRequest, TokenResponse,
    RefreshTokenRequest, UserProfileResponse
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["Authentication"])


def _generate_employee_id(db: Session) -> str:
    """Create a unique employee ID when the user does not provide one."""
    while True:
        candidate = f"EMP-{uuid.uuid4().hex[:8].upper()}"
        if not db.query(User).filter(User.employee_id == candidate).first():
            return candidate


# ── Register ──────────────────────────────────────────────────────────────────
@router.post("/register", response_model=UserRegisterResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegisterRequest, db: Session = Depends(get_db)):
    """Register a new employee account."""
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email already registered.")

    employee_id = (payload.employee_id or "").strip()
    if employee_id:
        if db.query(User).filter(User.employee_id == employee_id).first():
            raise HTTPException(status_code=400, detail="Employee ID already in use.")
    else:
        employee_id = _generate_employee_id(db)

    allowed_roles = {"Employee", "HR", "Admin"}
    role = payload.role if payload.role in allowed_roles else "Employee"
    department = (payload.department or "").strip() or "General"
    designation = (payload.designation or "").strip() or "Employee"

    user = User(
        employee_id=employee_id,
        name=payload.name.strip(),
        email=payload.email,
        department=department,
        designation=designation,
        experience=payload.experience or "Mid-level",
        skills=payload.skills or "",
        role=role,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    logger.info(f"New user registered: {user.email} (role={role})")
    return UserRegisterResponse(
        id=user.id,
        employee_id=user.employee_id,
        name=user.name,
        email=user.email,
        department=user.department,
        designation=user.designation,
        role=user.role,
        message="Registration successful. Welcome aboard!",
    )


# ── Login ─────────────────────────────────────────────────────────────────────
@router.post("/login", response_model=TokenResponse)
def login(payload: UserLoginRequest, db: Session = Depends(get_db)):
    """Authenticate an employee and return JWT tokens."""
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token_data = {"sub": user.email, "role": user.role, "user_id": user.id}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)
    logger.info(f"User logged in: {user.email}")
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user_id=user.id,
        name=user.name,
        role=user.role,
        department=user.department,
    )


# ── Token Refresh ─────────────────────────────────────────────────────────────
@router.post("/refresh", response_model=TokenResponse)
def refresh_token(payload: RefreshTokenRequest, db: Session = Depends(get_db)):
    """Exchange a refresh token for a new access token."""
    token_payload = verify_token(payload.refresh_token, token_type="refresh")
    email = token_payload.get("sub")
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    token_data = {"sub": user.email, "role": user.role, "user_id": user.id}
    return TokenResponse(
        access_token=create_access_token(token_data),
        refresh_token=create_refresh_token(token_data),
        user_id=user.id,
        name=user.name,
        role=user.role,
        department=user.department,
    )


from backend.auth.security import get_current_user  # noqa: E402


# ── Profile ───────────────────────────────────────────────────────────────────
@router.get("/me", response_model=UserProfileResponse)
@router.get("/profile", response_model=UserProfileResponse)
def profile(current_user: User = Depends(get_current_user)):
    """Get authenticated user profile."""
    return current_user
