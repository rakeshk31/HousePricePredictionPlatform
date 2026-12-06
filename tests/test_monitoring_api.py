from fastapi.testclient import TestClient

from house_price_platform.main import app

client = TestClient(app)


def test_pipeline_history_endpoint():
    response = client.get("/api/pipeline/history")

    assert response.status_code == 200

    result = response.json()

    assert "total_runs" in result
    assert "returned_runs" in result
    assert "runs" in result
    assert isinstance(result["runs"], list)


def test_pipeline_history_limit():
    response = client.get("/api/pipeline/history?limit=1")

    assert response.status_code == 200
    assert response.json()["returned_runs"] <= 1


def test_pipeline_history_invalid_limit():
    response = client.get("/api/pipeline/history?limit=0")

    assert response.status_code == 422


def test_pipeline_events_endpoint():
    response = client.get("/api/pipeline/events")

    assert response.status_code == 200

    result = response.json()

    assert "total_events" in result
    assert "returned_events" in result
    assert "events" in result
    assert isinstance(result["events"], list)


def test_pipeline_events_limit():
    response = client.get("/api/pipeline/events?limit=2")

    assert response.status_code == 200
    assert response.json()["returned_events"] <= 2


def test_pipeline_events_invalid_limit():
    response = client.get("/api/pipeline/events?limit=0")

    assert response.status_code == 422