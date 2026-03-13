from datetime import date, timedelta
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db.session import get_db
from app.models.user import User
from app.models.project import Project
from app.models.metrics import (
    DailySummaryMetric, ChannelMetric, LandingPageMetric,
    DeviceMetric, EventMetric,
)
from app.schemas.dashboard import (
    SummaryDashboard, ChannelsDashboard, LandingPagesDashboard,
    DevicesDashboard, EventsDashboard, Period, KpiValue, DailyPoint,
    ChannelRow, LandingPageRow, DeviceRow, EventRow,
)
from app.core.dependencies import get_current_user
from app.utils.csv_mappings import DEVICE_LABELS, GA4_STANDARD_EVENT_LABELS

router = APIRouter(tags=["dashboard"])


async def _get_project_or_404(project_id: str, user_id: str, db: AsyncSession) -> Project:
    result = await db.execute(
        select(Project).where(Project.id == project_id, Project.user_id == user_id)
    )
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(
            status_code=404,
            detail={"code": "PROJECT_NOT_FOUND", "message": "プロジェクトが見つかりません。"},
        )
    return p


def _calc_trend(key: str, current: Optional[float], prev: Optional[float]) -> KpiValue:
    """KPI値と前期間比を計算"""
    if current is None:
        return KpiValue()

    change_rate = None
    trend = None
    if prev and prev != 0:
        change_rate = (current - prev) / abs(prev)
        # 直帰率・離脱率は下がるほど良い
        inverse_keys = {"bounce_rate", "conversion_rate"}  # conversion_rate は上がるほど良いので除外
        bad_when_up = {"bounce_rate"}
        if key in bad_when_up:
            trend = "down_good" if change_rate < 0 else "up_bad"
        else:
            trend = "up" if change_rate >= 0 else "down_bad"

    return KpiValue(
        value=float(current) if current is not None else None,
        prev_value=float(prev) if prev is not None else None,
        change_rate=float(change_rate) if change_rate is not None else None,
        trend=trend,
    )


@router.get("/projects/{project_id}/dashboard/summary", response_model=SummaryDashboard)
async def dashboard_summary(
    project_id: str,
    period_start: date = Query(...),
    period_end: date = Query(...),
    compare: bool = Query(True),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_project_or_404(project_id, current_user.id, db)

    period_days = (period_end - period_start).days + 1
    prev_end = period_start - timedelta(days=1)
    prev_start = prev_end - timedelta(days=period_days - 1)

    # 現在期間
    result = await db.execute(
        select(DailySummaryMetric)
        .where(
            DailySummaryMetric.project_id == project_id,
            DailySummaryMetric.date >= period_start,
            DailySummaryMetric.date <= period_end,
        )
        .order_by(DailySummaryMetric.date)
    )
    current_rows = result.scalars().all()

    # 前期間
    prev_rows = []
    if compare:
        result = await db.execute(
            select(DailySummaryMetric)
            .where(
                DailySummaryMetric.project_id == project_id,
                DailySummaryMetric.date >= prev_start,
                DailySummaryMetric.date <= prev_end,
            )
        )
        prev_rows = result.scalars().all()

    def _sum(rows, attr):
        vals = [getattr(r, attr) for r in rows if getattr(r, attr) is not None]
        return sum(vals) if vals else None

    def _avg(rows, attr):
        vals = [float(getattr(r, attr)) for r in rows if getattr(r, attr) is not None]
        return sum(vals) / len(vals) if vals else None

    kpis = {
        "sessions": _calc_trend("sessions", _sum(current_rows, "sessions"), _sum(prev_rows, "sessions")),
        "users": _calc_trend("users", _sum(current_rows, "users"), _sum(prev_rows, "users")),
        "new_users": _calc_trend("new_users", _sum(current_rows, "new_users"), _sum(prev_rows, "new_users")),
        "pageviews": _calc_trend("pageviews", _sum(current_rows, "pageviews"), _sum(prev_rows, "pageviews")),
        "bounce_rate": _calc_trend("bounce_rate", _avg(current_rows, "bounce_rate"), _avg(prev_rows, "bounce_rate")),
        "avg_session_duration_sec": _calc_trend(
            "avg_session_duration_sec",
            _avg(current_rows, "avg_session_duration_sec"),
            _avg(prev_rows, "avg_session_duration_sec"),
        ),
        "conversions": _calc_trend("conversions", _sum(current_rows, "conversions"), _sum(prev_rows, "conversions")),
        "conversion_rate": _calc_trend(
            "conversion_rate",
            _avg(current_rows, "conversion_rate"),
            _avg(prev_rows, "conversion_rate"),
        ),
    }

    daily_trend = [
        DailyPoint(
            date=r.date,
            sessions=r.sessions,
            users=r.users,
            conversions=r.conversions,
        )
        for r in current_rows
    ]

    return SummaryDashboard(
        period=Period(start=period_start, end=period_end),
        kpis=kpis,
        daily_trend=daily_trend,
    )


@router.get("/projects/{project_id}/dashboard/channels", response_model=ChannelsDashboard)
async def dashboard_channels(
    project_id: str,
    period_start: date = Query(...),
    period_end: date = Query(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_project_or_404(project_id, current_user.id, db)

    result = await db.execute(
        select(ChannelMetric)
        .where(
            ChannelMetric.project_id == project_id,
            ChannelMetric.period_start == period_start,
            ChannelMetric.period_end == period_end,
        )
        .order_by(ChannelMetric.sessions.desc())
    )
    rows = result.scalars().all()
    total_sessions = sum(r.sessions or 0 for r in rows)

    channels = [
        ChannelRow(
            channel_group=r.channel_group,
            sessions=r.sessions,
            users=r.users,
            bounce_rate=float(r.bounce_rate) if r.bounce_rate else None,
            avg_session_duration_sec=float(r.avg_session_duration_sec) if r.avg_session_duration_sec else None,
            conversions=r.conversions,
            conversion_rate=float(r.conversion_rate) if r.conversion_rate else None,
            revenue=float(r.revenue) if r.revenue else None,
            sessions_share=(r.sessions / total_sessions) if total_sessions and r.sessions else None,
        )
        for r in rows
    ]

    return ChannelsDashboard(period=Period(start=period_start, end=period_end), channels=channels)


@router.get("/projects/{project_id}/dashboard/landing-pages", response_model=LandingPagesDashboard)
async def dashboard_landing_pages(
    project_id: str,
    period_start: date = Query(...),
    period_end: date = Query(...),
    limit: int = Query(20, ge=1, le=200),
    sort_by: str = Query("sessions"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_project_or_404(project_id, current_user.id, db)

    sort_col = {
        "sessions": LandingPageMetric.sessions,
        "conversions": LandingPageMetric.conversions,
        "bounce_rate": LandingPageMetric.bounce_rate,
    }.get(sort_by, LandingPageMetric.sessions)

    result = await db.execute(
        select(LandingPageMetric)
        .where(
            LandingPageMetric.project_id == project_id,
            LandingPageMetric.period_start == period_start,
            LandingPageMetric.period_end == period_end,
        )
        .order_by(sort_col.desc())
        .limit(limit)
    )
    rows = result.scalars().all()

    count_result = await db.execute(
        select(func.count(LandingPageMetric.id)).where(
            LandingPageMetric.project_id == project_id,
            LandingPageMetric.period_start == period_start,
            LandingPageMetric.period_end == period_end,
        )
    )
    total = count_result.scalar() or 0

    lps = [
        LandingPageRow(
            landing_page=r.landing_page,
            sessions=r.sessions,
            users=r.users,
            bounce_rate=float(r.bounce_rate) if r.bounce_rate else None,
            avg_session_duration_sec=float(r.avg_session_duration_sec) if r.avg_session_duration_sec else None,
            conversions=r.conversions,
            conversion_rate=float(r.conversion_rate) if r.conversion_rate else None,
            revenue=float(r.revenue) if r.revenue else None,
        )
        for r in rows
    ]

    return LandingPagesDashboard(period=Period(start=period_start, end=period_end), landing_pages=lps, total=total)


@router.get("/projects/{project_id}/dashboard/devices", response_model=DevicesDashboard)
async def dashboard_devices(
    project_id: str,
    period_start: date = Query(...),
    period_end: date = Query(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_project_or_404(project_id, current_user.id, db)

    result = await db.execute(
        select(DeviceMetric)
        .where(
            DeviceMetric.project_id == project_id,
            DeviceMetric.period_start == period_start,
            DeviceMetric.period_end == period_end,
        )
        .order_by(DeviceMetric.sessions.desc())
    )
    rows = result.scalars().all()
    total_sessions = sum(r.sessions or 0 for r in rows)

    devices = [
        DeviceRow(
            device_category=r.device_category,
            device_label=DEVICE_LABELS.get(r.device_category, r.device_category),
            sessions=r.sessions,
            users=r.users,
            bounce_rate=float(r.bounce_rate) if r.bounce_rate else None,
            avg_session_duration_sec=float(r.avg_session_duration_sec) if r.avg_session_duration_sec else None,
            conversions=r.conversions,
            conversion_rate=float(r.conversion_rate) if r.conversion_rate else None,
            revenue=float(r.revenue) if r.revenue else None,
            sessions_share=(r.sessions / total_sessions) if total_sessions and r.sessions else None,
        )
        for r in rows
    ]

    return DevicesDashboard(period=Period(start=period_start, end=period_end), devices=devices)


@router.get("/projects/{project_id}/dashboard/events", response_model=EventsDashboard)
async def dashboard_events(
    project_id: str,
    period_start: date = Query(...),
    period_end: date = Query(...),
    limit: int = Query(30, ge=1, le=200),
    sort_by: str = Query("event_count"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_project_or_404(project_id, current_user.id, db)

    sort_col = EventMetric.event_count if sort_by == "event_count" else EventMetric.users

    result = await db.execute(
        select(EventMetric)
        .where(
            EventMetric.project_id == project_id,
            EventMetric.period_start == period_start,
            EventMetric.period_end == period_end,
        )
        .order_by(sort_col.desc())
        .limit(limit)
    )
    rows = result.scalars().all()

    events = [
        EventRow(
            event_name=r.event_name,
            event_label=GA4_STANDARD_EVENT_LABELS.get(r.event_name),
            event_count=r.event_count,
            users=r.users,
            events_per_user=float(r.events_per_user) if r.events_per_user else None,
        )
        for r in rows
    ]

    return EventsDashboard(period=Period(start=period_start, end=period_end), events=events)
