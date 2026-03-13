"""
指標をDBに保存するサービス
"""

from datetime import date
from decimal import Decimal
from typing import Optional
import pandas as pd
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert as pg_insert

from app.models.metrics import (
    DailySummaryMetric, ChannelMetric, LandingPageMetric,
    DeviceMetric, EventMetric,
)


def _to_decimal(v) -> Optional[Decimal]:
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return None
    return Decimal(str(v))


def _to_int(v) -> Optional[int]:
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return None
    return int(v)


async def save_summary_metrics(
    db: AsyncSession,
    project_id: str,
    upload_id: str,
    df: pd.DataFrame,
) -> tuple[int, date, date]:
    """日別サマリー指標を保存し、(保存行数, period_start, period_end) を返す"""
    if df.empty:
        return 0, None, None

    rows = []
    for _, row in df.iterrows():
        rows.append({
            "project_id": project_id,
            "upload_id": upload_id,
            "date": row["date"],
            "sessions": _to_int(row.get("sessions")),
            "users": _to_int(row.get("users")),
            "new_users": _to_int(row.get("new_users")),
            "pageviews": _to_int(row.get("pageviews")),
            "bounce_rate": _to_decimal(row.get("bounce_rate")),
            "avg_session_duration_sec": _to_decimal(row.get("avg_session_duration_sec")),
            "conversions": _to_int(row.get("conversions")),
            "conversion_rate": _to_decimal(row.get("conversion_rate")),
            "revenue": _to_decimal(row.get("revenue")),
        })

    # PostgreSQL upsert
    stmt = pg_insert(DailySummaryMetric).values(rows)
    stmt = stmt.on_conflict_do_update(
        constraint="uq_dsm_project_date",
        set_={
            "upload_id": stmt.excluded.upload_id,
            "sessions": stmt.excluded.sessions,
            "users": stmt.excluded.users,
            "new_users": stmt.excluded.new_users,
            "pageviews": stmt.excluded.pageviews,
            "bounce_rate": stmt.excluded.bounce_rate,
            "avg_session_duration_sec": stmt.excluded.avg_session_duration_sec,
            "conversions": stmt.excluded.conversions,
            "conversion_rate": stmt.excluded.conversion_rate,
            "revenue": stmt.excluded.revenue,
        }
    )
    await db.execute(stmt)

    dates = df["date"].tolist()
    return len(rows), min(dates), max(dates)


async def save_channel_metrics(
    db: AsyncSession,
    project_id: str,
    upload_id: str,
    period_start: date,
    period_end: date,
    df: pd.DataFrame,
) -> int:
    if df.empty:
        return 0

    rows = []
    for _, row in df.iterrows():
        rows.append({
            "project_id": project_id,
            "upload_id": upload_id,
            "period_start": period_start,
            "period_end": period_end,
            "channel_group": row["channel_group"],
            "sessions": _to_int(row.get("sessions")),
            "users": _to_int(row.get("users")),
            "new_users": _to_int(row.get("new_users")),
            "bounce_rate": _to_decimal(row.get("bounce_rate")),
            "avg_session_duration_sec": _to_decimal(row.get("avg_session_duration_sec")),
            "conversions": _to_int(row.get("conversions")),
            "conversion_rate": _to_decimal(row.get("conversion_rate")),
            "revenue": _to_decimal(row.get("revenue")),
        })

    stmt = pg_insert(ChannelMetric).values(rows)
    stmt = stmt.on_conflict_do_update(
        constraint="uq_cm_project_period_channel",
        set_={k: stmt.excluded[k] for k in ["upload_id", "sessions", "users", "new_users", "bounce_rate", "avg_session_duration_sec", "conversions", "conversion_rate", "revenue"]},
    )
    await db.execute(stmt)
    return len(rows)


async def save_landing_page_metrics(
    db: AsyncSession,
    project_id: str,
    upload_id: str,
    period_start: date,
    period_end: date,
    df: pd.DataFrame,
) -> int:
    if df.empty:
        return 0

    rows = []
    for _, row in df.iterrows():
        rows.append({
            "project_id": project_id,
            "upload_id": upload_id,
            "period_start": period_start,
            "period_end": period_end,
            "landing_page": str(row["landing_page"])[:2000],
            "sessions": _to_int(row.get("sessions")),
            "users": _to_int(row.get("users")),
            "new_users": _to_int(row.get("new_users")),
            "bounce_rate": _to_decimal(row.get("bounce_rate")),
            "avg_session_duration_sec": _to_decimal(row.get("avg_session_duration_sec")),
            "conversions": _to_int(row.get("conversions")),
            "conversion_rate": _to_decimal(row.get("conversion_rate")),
            "revenue": _to_decimal(row.get("revenue")),
        })

    stmt = pg_insert(LandingPageMetric).values(rows)
    stmt = stmt.on_conflict_do_update(
        constraint="uq_lpm_project_period_lp",
        set_={k: stmt.excluded[k] for k in ["upload_id", "sessions", "users", "new_users", "bounce_rate", "avg_session_duration_sec", "conversions", "conversion_rate", "revenue"]},
    )
    await db.execute(stmt)
    return len(rows)


async def save_device_metrics(
    db: AsyncSession,
    project_id: str,
    upload_id: str,
    period_start: date,
    period_end: date,
    df: pd.DataFrame,
) -> int:
    if df.empty:
        return 0

    rows = []
    for _, row in df.iterrows():
        rows.append({
            "project_id": project_id,
            "upload_id": upload_id,
            "period_start": period_start,
            "period_end": period_end,
            "device_category": row["device_category"],
            "sessions": _to_int(row.get("sessions")),
            "users": _to_int(row.get("users")),
            "new_users": _to_int(row.get("new_users")),
            "bounce_rate": _to_decimal(row.get("bounce_rate")),
            "avg_session_duration_sec": _to_decimal(row.get("avg_session_duration_sec")),
            "conversions": _to_int(row.get("conversions")),
            "conversion_rate": _to_decimal(row.get("conversion_rate")),
            "revenue": _to_decimal(row.get("revenue")),
        })

    stmt = pg_insert(DeviceMetric).values(rows)
    stmt = stmt.on_conflict_do_update(
        constraint="uq_dm_project_period_device",
        set_={k: stmt.excluded[k] for k in ["upload_id", "sessions", "users", "new_users", "bounce_rate", "avg_session_duration_sec", "conversions", "conversion_rate", "revenue"]},
    )
    await db.execute(stmt)
    return len(rows)


async def save_event_metrics(
    db: AsyncSession,
    project_id: str,
    upload_id: str,
    period_start: date,
    period_end: date,
    df: pd.DataFrame,
) -> int:
    if df.empty:
        return 0

    rows = []
    for _, row in df.iterrows():
        rows.append({
            "project_id": project_id,
            "upload_id": upload_id,
            "period_start": period_start,
            "period_end": period_end,
            "event_name": row["event_name"],
            "event_count": _to_int(row.get("event_count")),
            "users": _to_int(row.get("users")),
            "events_per_user": _to_decimal(row.get("events_per_user")),
        })

    stmt = pg_insert(EventMetric).values(rows)
    stmt = stmt.on_conflict_do_update(
        constraint="uq_em_project_period_event",
        set_={k: stmt.excluded[k] for k in ["upload_id", "event_count", "users", "events_per_user"]},
    )
    await db.execute(stmt)
    return len(rows)
