import os
import uuid
from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.session import get_db
from app.models.user import User
from app.models.project import Project
from app.models.upload import Upload, UploadError
from app.schemas.upload import UploadResponse, UploadStatusResponse, UploadErrorDetail
from app.core.dependencies import get_current_user
from app.core.config import settings
from app.services.csv_normalizer import (
    load_csv_bytes, NormalizationError, NORMALIZER_MAP
)
from app.services.metrics_service import (
    save_summary_metrics, save_channel_metrics,
    save_landing_page_metrics, save_device_metrics, save_event_metrics,
)
from app.services.insight_service import generate_insights

router = APIRouter(tags=["uploads"])

VALID_CSV_TYPES = {"summary", "channels", "landing_pages", "devices", "events"}


@router.post("/projects/{project_id}/uploads", response_model=UploadResponse, status_code=202)
async def upload_csv(
    project_id: str,
    file: UploadFile = File(...),
    csv_type: str = Form(...),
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

    if csv_type not in VALID_CSV_TYPES:
        raise HTTPException(
            status_code=422,
            detail={"code": "INVALID_CSV_TYPE", "message": f"CSV種別が無効です。有効な値: {', '.join(VALID_CSV_TYPES)}"},
        )

    # ファイルサイズチェック
    raw = await file.read()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(raw) > max_bytes:
        raise HTTPException(
            status_code=422,
            detail={"code": "FILE_TOO_LARGE", "message": f"ファイルサイズが上限（{settings.MAX_UPLOAD_SIZE_MB}MB）を超えています。"},
        )

    # Uploadレコード作成
    upload = Upload(
        project_id=project_id,
        csv_type=csv_type,
        filename=file.filename or "upload.csv",
        status="processing",
        uploaded_by=current_user.id,
    )
    db.add(upload)
    await db.flush()
    upload_id = upload.id

    # CSV解析・保存
    try:
        df_raw = load_csv_bytes(raw, csv_type)
    except NormalizationError as e:
        upload.status = "error"
        upload.error_message = e.message
        err = UploadError(
            upload_id=upload_id,
            error_code=e.error_code,
            message=e.message,
        )
        db.add(err)
        await db.commit()
        raise HTTPException(
            status_code=422,
            detail={
                "status": "error",
                "message": e.message,
                "errors": [{"row": None, "column": None, "error_code": e.error_code, "message": e.message}],
            },
        )

    # 行数チェック
    if len(df_raw) > settings.MAX_CSV_ROWS:
        upload.status = "error"
        msg = f"CSVの行数が上限（{settings.MAX_CSV_ROWS:,}行）を超えています（{len(df_raw):,}行）。"
        upload.error_message = msg
        await db.commit()
        raise HTTPException(status_code=422, detail={"code": "TOO_MANY_ROWS", "message": msg})

    # 正規化
    normalizer = NORMALIZER_MAP[csv_type]
    df_normalized, row_errors = normalizer(df_raw)

    # 行レベルエラーをDB保存
    for err_dict in row_errors:
        err = UploadError(
            upload_id=upload_id,
            row_number=err_dict.get("row"),
            column_name=err_dict.get("column"),
            error_code=err_dict.get("error_code"),
            message=err_dict.get("message"),
            raw_value=err_dict.get("raw_value"),
        )
        db.add(err)

    if row_errors and df_normalized.empty:
        upload.status = "error"
        upload.error_message = "有効なデータ行がありませんでした。"
        await db.commit()
        raise HTTPException(
            status_code=422,
            detail={
                "status": "error",
                "message": "CSVの形式に問題があります。以下を確認してください。",
                "errors": row_errors,
            },
        )

    # 指標保存
    period_start: Optional[date] = None
    period_end: Optional[date] = None

    if csv_type == "summary":
        row_count, period_start, period_end = await save_summary_metrics(db, project_id, upload_id, df_normalized)
    else:
        # 非summaryはperiodをdataから推定（なければupload日付を使う）
        from datetime import datetime, timezone
        today = datetime.now(timezone.utc).date()
        period_start = today
        period_end = today
        if csv_type == "channels":
            row_count = await save_channel_metrics(db, project_id, upload_id, period_start, period_end, df_normalized)
        elif csv_type == "landing_pages":
            row_count = await save_landing_page_metrics(db, project_id, upload_id, period_start, period_end, df_normalized)
        elif csv_type == "devices":
            row_count = await save_device_metrics(db, project_id, upload_id, period_start, period_end, df_normalized)
        elif csv_type == "events":
            row_count = await save_event_metrics(db, project_id, upload_id, period_start, period_end, df_normalized)
        else:
            row_count = 0

    upload.status = "success"
    upload.row_count = row_count
    upload.period_start = period_start
    upload.period_end = period_end

    # インサイト生成（サマリーとチャネルのみ）
    if csv_type in ("summary", "channels", "devices") and period_start and period_end:
        await generate_insights(db, project_id, upload_id, period_start, period_end)

    await db.commit()

    return UploadResponse(
        upload_id=upload_id,
        status="success",
        message=f"CSVのアップロードが完了しました。{row_count}件のデータを保存しました。",
    )


@router.get("/projects/{project_id}/uploads/{upload_id}", response_model=UploadStatusResponse)
async def get_upload_status(
    project_id: str,
    upload_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Upload)
        .options(selectinload(Upload.errors))
        .join(Project)
        .where(
            Upload.id == upload_id,
            Upload.project_id == project_id,
            Project.user_id == current_user.id,
        )
    )
    upload = result.scalar_one_or_none()
    if not upload:
        raise HTTPException(
            status_code=404,
            detail={"code": "UPLOAD_NOT_FOUND", "message": "アップロード情報が見つかりません。"},
        )

    return UploadStatusResponse(
        id=upload.id,
        status=upload.status,
        csv_type=upload.csv_type,
        filename=upload.filename,
        period_start=upload.period_start,
        period_end=upload.period_end,
        row_count=upload.row_count,
        errors=[
            UploadErrorDetail(
                row=e.row_number,
                column=e.column_name,
                error_code=e.error_code,
                message=e.message,
                raw_value=e.raw_value,
            )
            for e in upload.errors
        ],
    )
