
import logging

from fastapi import FastAPI, HTTPException, status

from shared.schemas.sensor_event import SensorEvent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger("coldchain.ingestion")

app = FastAPI(
    title="ColdChain Sentinel - Ingestion Service",
    description="Receives and validates cold-chain sensor events.",
    version="0.1.0",
)

# Temporary in-memory deduplication.
# Replace with Redis/database storage in production.
processed_event_ids: set[str] = set()


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/events", status_code=status.HTTP_202_ACCEPTED)
def ingest_event(event: SensorEvent):
    event_id = str(event.event_id)

    if event_id in processed_event_ids:
        logger.warning(
            "Duplicate event rejected | event_id=%s",
            event_id,
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Duplicate sensor event",
        )

    processed_event_ids.add(event_id)

    logger.info(
        "Sensor event received | event_id=%s | shipment_id=%s | device_id=%s | temperature=%s",
        event_id,
        event.shipment_id,
        event.device_id,
        event.temperature,
    )

    return {
        "message": "Sensor event received successfully",
        "event_id": event_id,
        "shipment_id": event.shipment_id,
        "temperature": event.temperature,
        "cooling_status": event.cooling_status,
    }
