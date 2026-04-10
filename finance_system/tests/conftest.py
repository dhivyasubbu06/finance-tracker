"""Shared test fixtures."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models.user import Role
from app.services.auth import hash_password

TEST_DB = "sqlite:///./test.db"
engine = create_engine(TEST_DB, connect_args={"check_same_thread": False})
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def admin_token(client):
    """Register an admin and return the JWT."""
    client.post("/api/v1/auth/register", json={
        "username": "testadmin",
        "email": "admin@test.com",
        "password": "secret123",
        "role": "admin",
    })
    resp = client.post("/api/v1/auth/login", json={
        "username": "testadmin",
        "password": "secret123",
    })
    return resp.json()["access_token"]


@pytest.fixture
def viewer_token(client):
    client.post("/api/v1/auth/register", json={
        "username": "testviewer",
        "email": "viewer@test.com",
        "password": "secret123",
        "role": "viewer",
    })
    resp = client.post("/api/v1/auth/login", json={
        "username": "testviewer",
        "password": "secret123",
    })
    return resp.json()["access_token"]
