from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel


class InsightResponse(BaseModel):
    id: str
    insight_type: str
    severity: str
    title: str
    body: str
    metric_key: Optional[str] = None
    metric_value: Optional[float] = None
    period_start: Optional[date] = None
    period_end: Optional[date] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class InsightsListResponse(BaseModel):
    insights: List[InsightResponse]
    total: int


class MetricDictionaryItem(BaseModel):
    key: str
    label_ja: str
    label_en: str
    description_ja: str
    unit: Optional[str] = None
    category: Optional[str] = None

    model_config = {"from_attributes": True}
