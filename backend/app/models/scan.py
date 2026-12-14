
from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime, timezone
from backend.app.core.database import Base

class Scan(Base):
    __tablename__ = "scans"

    id = Column(Integer, primary_key=True, index=True)
    crop = Column(String, nullable=False)
    pest = Column(String, nullable=True)
    damage_type = Column(String, nullable=True)
    confidence = Column(Float, nullable=True)
    image_path = Column(String, nullable=True)
    recommendation = Column(String, nullable=True)
    language = Column(String, default="English")
    status = Column(String, default="pending")
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )