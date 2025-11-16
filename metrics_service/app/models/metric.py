from uuid import UUID
from datetime import datetime
from typing import Dict, Any, Optional, List  # Добавляем импорт
from pydantic import BaseModel, ConfigDict

class MetricBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    name: str
    value: float
    tags: Dict[str, Any] = {}

class Metric(MetricBase):
    id: str
    timestamp: datetime

class MetricCreate(MetricBase):
    pass

class MetricFilter(BaseModel):
    name: Optional[str] = None
    tags: Optional[Dict[str, Any]] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class Report(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    name: str
    filters: MetricFilter
    file_path: str
    created_at: datetime