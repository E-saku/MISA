import uuid
from datetime import datetime, timezone, date
from decimal import Decimal
from sqlalchemy import String, Integer, BigInteger, Numeric, DateTime, Date, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class DailySummaryMetric(Base):
    __tablename__ = "daily_summary_metrics"
    __table_args__ = (UniqueConstraint("project_id", "date", name="uq_dsm_project_date"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    upload_id: Mapped[str] = mapped_column(String(36), ForeignKey("uploads.id", ondelete="CASCADE"), nullable=False)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    sessions: Mapped[int | None] = mapped_column(Integer, nullable=True)
    users: Mapped[int | None] = mapped_column(Integer, nullable=True)
    new_users: Mapped[int | None] = mapped_column(Integer, nullable=True)
    pageviews: Mapped[int | None] = mapped_column(Integer, nullable=True)
    bounce_rate: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    avg_session_duration_sec: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    conversions: Mapped[int | None] = mapped_column(Integer, nullable=True)
    conversion_rate: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    revenue: Mapped[Decimal | None] = mapped_column(Numeric(15, 2), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class ChannelMetric(Base):
    __tablename__ = "channel_metrics"
    __table_args__ = (UniqueConstraint("project_id", "period_start", "period_end", "channel_group", name="uq_cm_project_period_channel"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    upload_id: Mapped[str] = mapped_column(String(36), ForeignKey("uploads.id", ondelete="CASCADE"), nullable=False)
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)
    channel_group: Mapped[str] = mapped_column(String(100), nullable=False)
    sessions: Mapped[int | None] = mapped_column(Integer, nullable=True)
    users: Mapped[int | None] = mapped_column(Integer, nullable=True)
    new_users: Mapped[int | None] = mapped_column(Integer, nullable=True)
    bounce_rate: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    avg_session_duration_sec: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    conversions: Mapped[int | None] = mapped_column(Integer, nullable=True)
    conversion_rate: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    revenue: Mapped[Decimal | None] = mapped_column(Numeric(15, 2), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class LandingPageMetric(Base):
    __tablename__ = "landing_page_metrics"
    __table_args__ = (UniqueConstraint("project_id", "period_start", "period_end", "landing_page", name="uq_lpm_project_period_lp"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    upload_id: Mapped[str] = mapped_column(String(36), ForeignKey("uploads.id", ondelete="CASCADE"), nullable=False)
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)
    landing_page: Mapped[str] = mapped_column(String(2000), nullable=False)
    sessions: Mapped[int | None] = mapped_column(Integer, nullable=True)
    users: Mapped[int | None] = mapped_column(Integer, nullable=True)
    new_users: Mapped[int | None] = mapped_column(Integer, nullable=True)
    bounce_rate: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    avg_session_duration_sec: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    conversions: Mapped[int | None] = mapped_column(Integer, nullable=True)
    conversion_rate: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    revenue: Mapped[Decimal | None] = mapped_column(Numeric(15, 2), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class DeviceMetric(Base):
    __tablename__ = "device_metrics"
    __table_args__ = (UniqueConstraint("project_id", "period_start", "period_end", "device_category", name="uq_dm_project_period_device"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    upload_id: Mapped[str] = mapped_column(String(36), ForeignKey("uploads.id", ondelete="CASCADE"), nullable=False)
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)
    device_category: Mapped[str] = mapped_column(String(50), nullable=False)
    sessions: Mapped[int | None] = mapped_column(Integer, nullable=True)
    users: Mapped[int | None] = mapped_column(Integer, nullable=True)
    new_users: Mapped[int | None] = mapped_column(Integer, nullable=True)
    bounce_rate: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    avg_session_duration_sec: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    conversions: Mapped[int | None] = mapped_column(Integer, nullable=True)
    conversion_rate: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    revenue: Mapped[Decimal | None] = mapped_column(Numeric(15, 2), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class EventMetric(Base):
    __tablename__ = "event_metrics"
    __table_args__ = (UniqueConstraint("project_id", "period_start", "period_end", "event_name", name="uq_em_project_period_event"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id: Mapped[str] = mapped_column(String(36), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    upload_id: Mapped[str] = mapped_column(String(36), ForeignKey("uploads.id", ondelete="CASCADE"), nullable=False)
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)
    event_name: Mapped[str] = mapped_column(String(200), nullable=False)
    event_count: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    users: Mapped[int | None] = mapped_column(Integer, nullable=True)
    events_per_user: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
