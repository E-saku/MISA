"""
ルールベースインサイト生成サービス
"""

from datetime import date
from decimal import Decimal
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete

from app.models.insight import Insight
from app.models.metrics import DailySummaryMetric, ChannelMetric, LandingPageMetric, DeviceMetric


async def generate_insights(
    db: AsyncSession,
    project_id: str,
    upload_id: str,
    period_start: date,
    period_end: date,
) -> list[Insight]:
    """アップロード完了時にインサイトを自動生成"""
    # 既存の同期間インサイトを削除（上書き）
    await db.execute(
        delete(Insight).where(
            Insight.project_id == project_id,
            Insight.period_start == period_start,
            Insight.period_end == period_end,
            Insight.upload_id == upload_id,
        )
    )

    insights: list[Insight] = []

    # サマリーインサイト
    summary_insights = await _generate_summary_insights(db, project_id, upload_id, period_start, period_end)
    insights.extend(summary_insights)

    # LP直帰率インサイト
    lp_insights = await _generate_lp_insights(db, project_id, upload_id, period_start, period_end)
    insights.extend(lp_insights)

    # デバイスギャップインサイト
    device_insights = await _generate_device_insights(db, project_id, upload_id, period_start, period_end)
    insights.extend(device_insights)

    # チャネル機会インサイト
    channel_insights = await _generate_channel_insights(db, project_id, upload_id, period_start, period_end)
    insights.extend(channel_insights)

    for insight in insights:
        db.add(insight)

    await db.flush()
    return insights


async def _generate_summary_insights(
    db: AsyncSession,
    project_id: str,
    upload_id: str,
    period_start: date,
    period_end: date,
) -> list[Insight]:
    insights = []

    # 現在期間の合計セッション数
    result = await db.execute(
        select(func.sum(DailySummaryMetric.sessions)).where(
            DailySummaryMetric.project_id == project_id,
            DailySummaryMetric.date >= period_start,
            DailySummaryMetric.date <= period_end,
        )
    )
    current_sessions = result.scalar() or 0

    # 前期間（同じ日数分）
    period_days = (period_end - period_start).days + 1
    from datetime import timedelta
    prev_end = period_start - timedelta(days=1)
    prev_start = prev_end - timedelta(days=period_days - 1)

    result = await db.execute(
        select(func.sum(DailySummaryMetric.sessions)).where(
            DailySummaryMetric.project_id == project_id,
            DailySummaryMetric.date >= prev_start,
            DailySummaryMetric.date <= prev_end,
        )
    )
    prev_sessions = result.scalar() or 0

    if prev_sessions and prev_sessions > 0 and current_sessions > 0:
        change_rate = (current_sessions - prev_sessions) / prev_sessions

        if change_rate >= 0.2:
            insights.append(Insight(
                project_id=project_id,
                upload_id=upload_id,
                insight_type="kpi_trend",
                severity="info",
                title=f"セッション数が前の期間より {change_rate:.0%} 増加しています",
                body="Webサイトへの訪問が増えています。どのチャネルからの流入が増えているかチャネル分析で確認しましょう。",
                metric_key="sessions",
                metric_value=Decimal(str(current_sessions)),
                threshold=Decimal("0.2"),
                period_start=period_start,
                period_end=period_end,
            ))
        elif change_rate <= -0.2:
            insights.append(Insight(
                project_id=project_id,
                upload_id=upload_id,
                insight_type="kpi_trend",
                severity="warning",
                title=f"セッション数が前の期間より {abs(change_rate):.0%} 減少しています",
                body="訪問者が減っています。広告停止や検索順位の変動がなかったか確認してください。",
                metric_key="sessions",
                metric_value=Decimal(str(current_sessions)),
                threshold=Decimal("-0.2"),
                period_start=period_start,
                period_end=period_end,
            ))

    return insights


async def _generate_lp_insights(
    db: AsyncSession,
    project_id: str,
    upload_id: str,
    period_start: date,
    period_end: date,
) -> list[Insight]:
    insights = []

    result = await db.execute(
        select(LandingPageMetric).where(
            LandingPageMetric.project_id == project_id,
            LandingPageMetric.period_start == period_start,
            LandingPageMetric.period_end == period_end,
            LandingPageMetric.bounce_rate >= Decimal("0.6"),
            LandingPageMetric.sessions >= 100,
        ).order_by(LandingPageMetric.bounce_rate.desc()).limit(3)
    )
    high_bounce_lps = result.scalars().all()

    for lp in high_bounce_lps:
        bounce_pct = float(lp.bounce_rate) * 100
        insights.append(Insight(
            project_id=project_id,
            upload_id=upload_id,
            insight_type="lp_underperform",
            severity="warning",
            title=f"「{lp.landing_page[:50]}」の直帰率が高すぎます（{bounce_pct:.0f}%）",
            body=(
                f"このページを最初に訪れた訪問者の {bounce_pct:.0f}% がすぐに帰ってしまっています。"
                "ページの内容がユーザーの期待に合っているか、読み込み速度は問題ないか確認してください。"
            ),
            metric_key="bounce_rate",
            metric_value=lp.bounce_rate,
            threshold=Decimal("0.6"),
            period_start=period_start,
            period_end=period_end,
        ))

    return insights


async def _generate_device_insights(
    db: AsyncSession,
    project_id: str,
    upload_id: str,
    period_start: date,
    period_end: date,
) -> list[Insight]:
    insights = []

    result = await db.execute(
        select(DeviceMetric).where(
            DeviceMetric.project_id == project_id,
            DeviceMetric.period_start == period_start,
            DeviceMetric.period_end == period_end,
        )
    )
    devices = {d.device_category: d for d in result.scalars().all()}

    mobile = devices.get("mobile")
    desktop = devices.get("desktop")

    if mobile and desktop and mobile.conversion_rate and desktop.conversion_rate:
        mobile_cv = float(mobile.conversion_rate)
        desktop_cv = float(desktop.conversion_rate)
        if desktop_cv > 0 and mobile_cv < desktop_cv * 0.5:
            insights.append(Insight(
                project_id=project_id,
                upload_id=upload_id,
                insight_type="device_gap",
                severity="warning",
                title="スマートフォンからのコンバージョン率がパソコンの半分以下です",
                body=(
                    f"パソコン: {desktop_cv:.1%}、スマートフォン: {mobile_cv:.1%}。"
                    "スマートフォンユーザーがコンバージョンしにくい状態です。"
                    "モバイルページの使いやすさや、フォームの入力しやすさを見直してください。"
                ),
                metric_key="mobile_conversion_rate",
                metric_value=Decimal(str(mobile_cv)),
                threshold=Decimal(str(desktop_cv * 0.5)),
                period_start=period_start,
                period_end=period_end,
            ))

    return insights


async def _generate_channel_insights(
    db: AsyncSession,
    project_id: str,
    upload_id: str,
    period_start: date,
    period_end: date,
) -> list[Insight]:
    insights = []

    result = await db.execute(
        select(ChannelMetric).where(
            ChannelMetric.project_id == project_id,
            ChannelMetric.period_start == period_start,
            ChannelMetric.period_end == period_end,
        )
    )
    channels = result.scalars().all()
    if not channels:
        return insights

    total_sessions = sum(c.sessions or 0 for c in channels)
    if total_sessions == 0:
        return insights

    total_conversions = sum(c.conversions or 0 for c in channels)
    avg_cv_rate = total_conversions / total_sessions if total_sessions > 0 else 0

    for ch in channels:
        if not ch.sessions or not ch.conversion_rate:
            continue
        cv_rate = float(ch.conversion_rate)
        sessions_share = (ch.sessions or 0) / total_sessions

        if cv_rate >= avg_cv_rate * 1.5 and sessions_share <= 0.1:
            insights.append(Insight(
                project_id=project_id,
                upload_id=upload_id,
                insight_type="channel_opportunity",
                severity="info",
                title=f"「{ch.channel_group}」はCV率が高いのに流入が少ない状態です",
                body=(
                    f"CV率 {cv_rate:.1%}（全体平均 {avg_cv_rate:.1%}）と高い成果を出していますが、"
                    f"流入シェアは {sessions_share:.0%} にとどまっています。"
                    "このチャネルに投資を増やすことで、効率的にコンバージョンを増やせる可能性があります。"
                ),
                metric_key="channel_conversion_rate",
                metric_value=Decimal(str(cv_rate)),
                threshold=Decimal(str(avg_cv_rate * 1.5)),
                period_start=period_start,
                period_end=period_end,
            ))

    return insights
