from services.ingestion_service.app.database import Base, engine
from services.ingestion_service.app.models import SensorEventRecord

Base.metadata.create_all(bind=engine)

print("Database tables created successfully!")