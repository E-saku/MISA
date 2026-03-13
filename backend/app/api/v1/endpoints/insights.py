from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.db.session import get_db
from app.models.user import User
from app.models.project import Project
from app.models.insight import Insight
from app.models.metric_dictionary import MetricDictionary
from app.schemas.insight import InsightsListResponse, InsightResponse, MetricDictionaryItem
from app.core.dependencies import get_current_user

router = APIRouter(tags=["insights"])


@router.get("/projects/{project_id}/insights", response_model=InsightsListResponse)
async def get_insights(
    project_id: str,
    period_start: Optional[date] = Query(None),
    period_end: Optional[date] = Query(None),
    severity: Optional[str] = Query(None),
    dismissed: bool = Query(False),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # プロジェクト存在確認
    result = await db.execute(
        select(Project).where(Project.id == project_id, Project.user_id == current_user.id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(
            status_code=404,
            detail={"code": "PROJECT_NOT_FOUND", "message": "プロジェクトが見つかりません。"},
        )

    stmt = select(Insight).where(
        Insight.project_id == project_id,
        Insight.is_dismissed == dismissed,
    )

    if period_start:
        stmt = stmt.where(Insight.period_start >= period_start)
    if period_end:
        stmt = stmt.where(Insight.period_end <= period_end)
    if severity:
        stmt = stmt.where(Insight.severity == severity)

    stmt = stmt.order_by(Insight.created_at.desc())
    result = await db.execute(stmt)
    insights = result.scalars().all()

    return InsightsListResponse(
        insights=[
            InsightResponse(
                id=i.id,
                insight_type=i.insight_type,
                severity=i.severity,
                title=i.title,
                body=i.body,
                metric_key=i.metric_key,
                metric_value=float(i.metric_value) if i.metric_value else None,
                period_start=i.period_start,
                period_end=i.period_end,
                created_at=i.created_at,
            )
            for i in insights
        ],
        total=len(insights),
    )


@router.patch("/projects/{project_id}/insights/{insight_id}/dismiss")
async def dismiss_insight(
    project_id: str,
    insight_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Insight)
        .join(Project)
        .where(
            Insight.id == insight_id,
            Insight.project_id == project_id,
            Project.user_id == current_user.id,
        )
    )
    insight = result.scalar_one_or_none()
    if not insight:
        raise HTTPException(
            status_code=404,
            detail={"code": "INSIGHT_NOT_FOUND", "message": "インサイトが見つかりません。"},
        )
    insight.is_dismissed = True
    await db.commit()
    return {"id": insight.id, "is_dismissed": True}


@router.get("/metric-dictionary", response_model=dict)
async def get_metric_dictionary(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(MetricDictionary).order_by(MetricDictionary.id))
    items = result.scalars().all()
    return {
        "metrics": [
            MetricDictionaryItem(
                key=m.key,
                label_ja=m.label_ja,
                label_en=m.label_en,
                description_ja=m.description_ja,
                unit=m.unit,
                category=m.category,
            )
            for m in items
        ]
    }
