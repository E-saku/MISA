from datetime import date
from decimal import Decimal
from typing import Optional, List, Dict, Any
from pydantic import BaseModel


class Period(BaseModel):
    start: date
    end: date


class KpiValue(BaseModel):
    value: Optional[float] = None
    prev_value: Optional[float] = None
    change_rate: Optional[float] = None
    trend: Optional[str] = None  # 'up' | 'down_good' | 'down_bad'


class DailyPoint(BaseModel):
    date: date
    sessions: Optional[int] = None
    users: Optional[int] = None
    conversions: Optional[int] = None


class SummaryDashboard(BaseModel):
    period: Period
    kpis: Dict[str, KpiValue]
    daily_trend: List[DailyPoint]


class ChannelRow(BaseModel):
    channel_group: str
    sessions: Optional[int] = None
    users: Optional[int] = None
    bounce_rate: Optional[float] = None
    avg_session_duration_sec: Optional[float] = None
    conversions: Optional[int] = None
    conversion_rate: Optional[float] = None
    revenue: Optional[float] = None
    sessions_share: Optional[float] = None


class ChannelsDashboard(BaseModel):
    period: Period
    channels: List[ChannelRow]


class LandingPageRow(BaseModel):
    landing_page: str
    sessions: Optional[int] = None
    users: Optional[int] = None
    bounce_rate: Optional[float] = None
    avg_session_duration_sec: Optional[float] = None
    conversions: Optional[int] = None
    conversion_rate: Optional[float] = None
    revenue: Optional[float] = None


class LandingPagesDashboard(BaseModel):
    period: Period
    landing_pages: List[LandingPageRow]
    total: int


class DeviceRow(BaseModel):
    device_category: str
    device_label: str
    sessions: Optional[int] = None
    users: Optional[int] = None
    bounce_rate: Optional[float] = None
    avg_session_duration_sec: Optional[float] = None
    conversions: Optional[int] = None
    conversion_rate: Optional[float] = None
    revenue: Optional[float] = None
    sessions_share: Optional[float] = None


class DevicesDashboard(BaseModel):
    period: Period
    devices: List[DeviceRow]


class EventRow(BaseModel):
    event_name: str
    event_label: Optional[str] = None
    event_count: Optional[int] = None
    users: Optional[int] = None
    events_per_user: Optional[float] = None


class EventsDashboard(BaseModel):
    period: Period
    events: List[EventRow]
