"""
test_auth.py — Unit tests for authentication endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from backend.database.connection import Base, get_db

# ── In-memory test database ───────────────────────────────────────────────────
TEST_DATABASE_URL = "sqlite:///./test_onboarding.db"
test_engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=test_engine)
    app.dependency_overrides[get_db] = override_get_db
    yield
    Base.metadata.drop_all(bind=test_engine)
    app.dependency_overrides.clear()


client = TestClient(app)

# ── Test Payloads ─────────────────────────────────────────────────────────────
VALID_USER = {
    "name": "Test Employee",
    "email": "testemployee@company.com",
    "employee_id": "EMP001",
    "department": "Engineering",
    "designation": "Software Engineer",
    "experience": "Mid-level",
    "skills": "Python, SQL",
    "role": "Employee",
    "password": "SecurePass123!",
}


# ── Registration Tests ────────────────────────────────────────────────────────
def test_register_success():
    resp = client.post("/api/auth/register", json=VALID_USER)
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == VALID_USER["email"]
    assert data["role"] == "Employee"
    assert "message" in data


def test_register_duplicate_email():
    client.post("/api/auth/register", json=VALID_USER)
    resp = client.post("/api/auth/register", json=VALID_USER)
    assert resp.status_code == 400
    assert "already registered" in resp.json()["detail"]


def test_register_auto_generates_employee_id():
    payload = {k: v for k, v in VALID_USER.items() if k != "employee_id"}
    resp = client.post("/api/auth/register", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["employee_id"]
    assert data["employee_id"].startswith("EMP-")


def test_register_minimal_fields():
    payload = {
        "name": "Minimal User",
        "email": "minimal@company.com",
        "password": "SecurePass123!",
    }
    resp = client.post("/api/auth/register", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["department"] == "General"
    assert data["designation"] == "Employee"


# ── Login Tests ───────────────────────────────────────────────────────────────
def test_login_success():
    client.post("/api/auth/register", json=VALID_USER)
    resp = client.post("/api/auth/login", json={
        "email": VALID_USER["email"],
        "password": VALID_USER["password"],
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["role"] == "Employee"


def test_login_wrong_password():
    client.post("/api/auth/register", json=VALID_USER)
    resp = client.post("/api/auth/login", json={
        "email": VALID_USER["email"],
        "password": "WrongPassword",
    })
    assert resp.status_code == 401


def test_login_unknown_email():
    resp = client.post("/api/auth/login", json={
        "email": "nobody@company.com",
        "password": "SomePass",
    })
    assert resp.status_code == 401


# ── Profile Tests ─────────────────────────────────────────────────────────────
def test_get_profile_authenticated():
    client.post("/api/auth/register", json=VALID_USER)
    login = client.post("/api/auth/login", json={
        "email": VALID_USER["email"],
        "password": VALID_USER["password"],
    })
    token = login.json()["access_token"]
    resp = client.get("/api/auth/profile", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    assert resp.json()["email"] == VALID_USER["email"]


def test_get_profile_unauthenticated():
    resp = client.get("/api/auth/profile")
    assert resp.status_code == 401
