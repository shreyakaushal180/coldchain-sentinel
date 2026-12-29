
from datetime import datetime, timezone
from uuid import uuid4

from fastapi.testclient import TestClient

from services.ingestion_service.app.main import app


def valid_payload():
    return {
        "event_id": str(uuid4()),
        "shipment_id": "SHIP-001",
        "device_id": "SENSOR-001",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperature": 4.5,
        "humidity": 65.0,
        "latitude": 28.6139,
        "longitude": 77.2090,
        "door_open": False,
        "cooling_status": "ON",
    }


def test_health_endpoint(client: TestClient):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "connected",
    }


def test_ingest_valid_event(client: TestClient):
    response = client.post("/events", json=valid_payload())

    assert response.status_code == 202
    assert response.json()["shipment_id"] == "SHIP-001"
    assert response.json()["message"] == "Sensor event stored successfully"


def test_ingest_duplicate_event(client: TestClient):
    payload = valid_payload()

    first_response = client.post("/events", json=payload)
    second_response = client.post("/events", json=payload)

    assert first_response.status_code == 202
    assert second_response.status_code == 409


def test_ingest_invalid_temperature(client: TestClient):
    payload = valid_payload()
    payload["temperature"] = 150

    response = client.post("/events", json=payload)

    assert response.status_code == 422


def test_ingest_invalid_cooling_status(client: TestClient):
    payload = valid_payload()
    payload["cooling_status"] = "BROKEN"

    response = client.post("/events", json=payload)

    assert response.status_code == 422