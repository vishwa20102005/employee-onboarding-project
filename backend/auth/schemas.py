from pydantic import BaseModel, EmailStr
from typing import Optional, List

# ── Registration ──────────────────────────────────────────────────────────────
class UserRegisterRequest(BaseModel):
    name: str
    email: EmailStr
    employee_id: str
    department: str
    designation: str
    experience: Optional[str] = None
    skills: Optional[str] = None          # comma-separated
    role: Optional[str] = "Employee"      # Employee | HR | Admin
    password: str

class UserRegisterResponse(BaseModel):
    id: int
    employee_id: str
    name: str
    email: str
    department: str
    designation: str
    role: str
    message: str

    class Config:
        from_attributes = True

# ── Login ─────────────────────────────────────────────────────────────────────
class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user_id: int
    name: str
    role: str
    department: str

# ── Refresh ───────────────────────────────────────────────────────────────────
class RefreshTokenRequest(BaseModel):
    refresh_token: str

# ── User Profile ──────────────────────────────────────────────────────────────
class UserProfileResponse(BaseModel):
    id: int
    employee_id: str
    name: str
    email: str
    department: str
    designation: str
    experience: Optional[str]
    skills: Optional[str]
    role: str

    class Config:
        from_attributes = True
