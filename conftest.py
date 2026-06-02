"""
conftest.py — Shared pytest fixtures for the test suite.
"""

import pytest
import os

# Force SQLite for all tests (no external DB needed)
os.environ.setdefault("DATABASE_URL", "sqlite:///./test_ci.db")
os.environ.setdefault("JWT_SECRET", "test_secret_key_for_ci_only")
