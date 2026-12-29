from datetime import datetime, timezone
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SensorEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: UUID
    shipment_id: str = Field(min_length=1, max_length=100)
    device_id: str = Field(min_length=1, max_length=100)

    timestamp: datetime

    temperature: float = Field(ge=-80, le=100)
    humidity: float = Field(ge=0, le=100)

    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    door_open: bool
    cooling_status: Literal["ON", "OFF", "FAULT", "UNKNOWN"]

    @field_validator("timestamp")
    @classmethod
    def timestamp_must_be_timezone_aware(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("Timestamp must include timezone information")
        return value.astimezone(timezone.utc)