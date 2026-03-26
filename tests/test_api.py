import os
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_cloudpulse.db"

from fastapi.testclient import TestClient

from backend.database import Base, engine
from backend.main import app

client = TestClient(app)


def setup_module() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def teardown_module() -> None:
    Base.metadata.drop_all(bind=engine)
    db_file = Path("test_cloudpulse.db")
    if db_file.exists():
        db_file.unlink()


def test_register_service() -> None:
    response = client.post(
        "/services",
        json={
            "name": "example",
            "url": "https://example.com",
            "latency_threshold_ms": 200,
            "error_rate_threshold": 0.2,
        },
    )
    assert response.status_code == 200
    assert response.json()["name"] == "example"


def test_collect_and_dashboard() -> None:
    response = client.post("/collect")
    assert response.status_code == 200
    payload = response.json()
    assert payload["services_checked"] >= 1

    dashboard = client.get("/dashboard")
    assert dashboard.status_code == 200
    assert len(dashboard.json()["items"]) >= 1
