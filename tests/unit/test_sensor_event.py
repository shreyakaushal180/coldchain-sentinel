from datetime import datetime, timezone
from uuid import uuid4

import pytest
from pydantic import ValidationError

from shared.schemas.sensor_event import SensorEvent


def valid_event():
    return {
        "event_id": uuid4(),
        "shipment_id": "SHIP-001",
        "device_id": "SENSOR-001",
        "timestamp": datetime.now(timezone.utc),
        "temperature": 4.5,
        "humidity": 65.0,
        "latitude": 28.6139,
        "longitude": 77.2090,
        "door_open": False,
        "cooling_status": "ON",
    }


def test_valid_sensor_event():
    event = SensorEvent(**valid_event())

    assert event.shipment_id == "SHIP-001"
    assert event.temperature == 4.5
    assert event.cooling_status == "ON"


def test_temperature_out_of_range():
    data = valid_event()
    data["temperature"] = 150

    with pytest.raises(ValidationError):
        SensorEvent(**data)


def test_humidity_out_of_range():
    data = valid_event()
    data["humidity"] = 120

    with pytest.raises(ValidationError):
        SensorEvent(**data)


def test_invalid_cooling_status():
    data = valid_event()
    data["cooling_status"] = "BROKEN"

    with pytest.raises(ValidationError):
        SensorEvent(**data)


def test_timestamp_must_be_timezone_aware():
    data = valid_event()
    data["timestamp"] = datetime(2026, 12, 29, 10, 0, 0)

    with pytest.raises(ValidationError):
        SensorEvent(**data)


def test_extra_fields_are_rejected():
    data = valid_event()
    data["unexpected_field"] = "invalid"

    with pytest.raises(ValidationError):
        SensorEvent(**data)