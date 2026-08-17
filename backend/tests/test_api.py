from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_reports_mock_source_without_api_key():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["data_source"] == "mock"


def test_analyze_returns_comparables_for_known_zip():
    payload = {
        "zip_code": "60614",
        "property_type": "Single Family",
        "square_feet": 2000,
        "bedrooms": 3,
        "bathrooms": 2,
        "months": 12,
        "sqft_tolerance": 500,
    }
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 200
    body = response.json()

    assert body["data_source"] == "mock"
    assert body["summary"]["count"] == 10  # matches _ZIP_60614_3BD_2BA_SFH size
    assert len(body["comparables"]) == body["summary"]["count"]
    assert body["trend_direction"] in {"increasing", "decreasing", "stable"}
    assert body["summary"]["average_sold_price"] is not None
    # Excluded records must not leak through.
    addresses = {c["address"] for c in body["comparables"]}
    assert "1300 N Cleveland Ave, Chicago, IL 60614" not in addresses  # wrong property type
    assert "1100 W Dickens Ave, Chicago, IL 60614" not in addresses  # wrong bedrooms


def test_analyze_respects_custom_sqft_tolerance():
    payload = {
        "zip_code": "60614",
        "property_type": "Single Family",
        "square_feet": 2000,
        "bedrooms": 3,
        "bathrooms": 2,
        "sqft_tolerance": 50,
    }
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 200
    assert response.json()["summary"]["count"] < 10


def test_analyze_returns_empty_summary_for_unknown_zip():
    payload = {
        "zip_code": "99999",
        "property_type": "Single Family",
        "square_feet": 2000,
        "bedrooms": 3,
        "bathrooms": 2,
    }
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["summary"]["count"] == 0
    assert body["comparables"] == []
    assert body["trend"] == []


def test_analyze_rejects_invalid_payload():
    response = client.post("/api/analyze", json={"zip_code": "60614"})
    assert response.status_code == 422
