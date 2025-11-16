from sqlalchemy import Column, String, DateTime, Float, Text
import uuid
from app.database import Base

class MetricSQL(Base):
    __tablename__ = "metrics"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    value = Column(Float, nullable=False)
    tags = Column(Text, nullable=True)  # Храним JSON как строку
    timestamp = Column(DateTime, nullable=False)

class ReportSQL(Base):
    __tablename__ = "reports"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    filters = Column(Text, nullable=True)  # Храним JSON как строку
    file_path = Column(String(500), nullable=False)
    created_at = Column(DateTime, nullable=False)