
from fastapi.testclient import TestClient

from house_price_platform.main import app

client = TestClient(app)


# A valid house-property request
VALID_PREDICTION_PAYLOAD = {
    "bedrooms": 3,
    "bathrooms": 2.5,
    "sqft_living": 1800,
    "sqft_lot": 5000,
    "floors": 1,
    "waterfront": 0,
    "view": 0,
    "condition": 3,
    "sqft_basement": 400,
    "property_age": 30,
    "is_renovated": 0,
    "basement_ratio": 0.2222,
    "city": "Seattle",
    "statezip": "WA 98103"
}


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_prediction_with_valid_input():
    response = client.post(
        "/api/predict",
        json=VALID_PREDICTION_PAYLOAD
    )

    assert response.status_code == 200

    result = response.json()

    assert result["predicted_price"] > 0
    assert result["currency"] == "USD"
    assert result["model"] == "Linear Regression"


def test_prediction_with_missing_field():
    payload = VALID_PREDICTION_PAYLOAD.copy()
    payload.pop("city")

    response = client.post("/api/predict", json=payload)

    assert response.status_code == 422


def test_prediction_with_unexpected_field():
    payload = VALID_PREDICTION_PAYLOAD.copy()
    payload["unexpected_field"] = "test"

    response = client.post("/api/predict", json=payload)

    assert response.status_code == 422
