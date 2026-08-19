import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app import models
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from backend.app.database import SessionLocal, engine


# Use a temporary SQLite DB for unit tests to avoid Docker/Postgres dependency
TEST_SQLITE_URL = "sqlite:///./test_unit.db"

# Recreate metadata for tests
engine_test = create_engine(TEST_SQLITE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)
models.Base.metadata.drop_all(bind=engine_test)
models.Base.metadata.create_all(bind=engine_test)


@pytest.fixture()
def client():
    # override the SessionLocal used by the app to point to test DB
    original_session = SessionLocal.registry()
    try:
        # Monkeypatch SessionLocal to use testing session
        SessionLocal.configure(bind=engine_test)
        with TestClient(app) as c:
            yield c
    finally:
        # restore (best effort)
        SessionLocal.configure(bind=engine)


def test_health(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json().get("status") == "ok"


def test_create_and_get_claimant(client):
    payload = {
        "claimant_id": "CLMT-000001",
        "first_name": "John",
        "last_name": "Doe",
        "date_of_birth": "1980-01-01",
        "address": "123 Main St",
        "eligibility_status": "ELIGIBLE"
    }
    r = client.post("/api/v1/claimants", json=payload)
    assert r.status_code == 201
    data = r.json()
    assert data["claimant_id"] == payload["claimant_id"]

    r2 = client.get(f"/api/v1/claimants/{payload['claimant_id']}")
    assert r2.status_code == 200
    assert r2.json()["first_name"] == "John"
