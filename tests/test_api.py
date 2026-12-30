from fastapi.testclient import TestClient

from api.main import app
import api.main as api_module


client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert "NextHorizon" in response.json()["message"]


def test_health_endpoint(monkeypatch):
    # Use sample data instead of loading the large real dataset.
    monkeypatch.setattr(
        api_module,
        "get_cached_agent_jobs",
        lambda: [{"title": "Data Analyst"}],
    )

    response = client.get("/health")

    assert response.status_code == 200
    data = response.json()

    assert data["status"] == "healthy"
    assert data["dataset_loaded"] is True
    assert data["total_jobs"] == 1