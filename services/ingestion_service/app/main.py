

import logging

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from services.ingestion_service.app.database import get_db
from services.ingestion_service.app.models import SensorEventRecord
from shared.schemas.sensor_event import SensorEvent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger("coldchain.ingestion")

app = FastAPI(
    title="ColdChain Sentinel - Ingestion Service",
    description="Receives and stores cold-chain sensor events.",
    version="0.1.0",
)


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception:
        logger.exception("Database health check failed")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database unavailable",
        )


@app.post("/events", status_code=status.HTTP_202_ACCEPTED)
def ingest_event(
    event: SensorEvent,
    db: Session = Depends(get_db),
):
    record = SensorEventRecord(
        event_id=str(event.event_id),
        shipment_id=event.shipment_id,
        device_id=event.device_id,
        timestamp=event.timestamp,
        temperature=event.temperature,
        humidity=event.humidity,
        latitude=event.latitude,
        longitude=event.longitude,
        door_open=event.door_open,
        cooling_status=event.cooling_status,
    )

    db.add(record)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        logger.warning(
            "Duplicate event rejected | event_id=%s",
            event.event_id,
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Duplicate sensor event",
        )

    logger.info(
        "Sensor event stored | event_id=%s | shipment_id=%s | temperature=%s",
        event.event_id,
        event.shipment_id,
        event.temperature,
    )

    return {
        "message": "Sensor event stored successfully",
        "event_id": str(event.event_id),
        "shipment_id": event.shipment_id,
        "temperature": event.temperature,
        "cooling_status": event.cooling_status,
    }