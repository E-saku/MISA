from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import List

from app.db.session import get_db
from app.models.user import User
from app.models.project import Project
from app.models.upload import Upload
from app.schemas.project import ProjectCreate, ProjectResponse, ProjectListItem, ProjectDetail, UploadSummary
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectResponse, status_code=201)
async def create_project(
    body: ProjectCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project = Project(
        user_id=current_user.id,
        name=body.name,
        description=body.description,
        ga4_property_id=body.ga4_property_id,
    )
    db.add(project)
    await db.commit()
    await db.refresh(project)
    return project


@router.get("", response_model=dict)
async def list_projects(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Project)
        .where(Project.user_id == current_user.id)
        .order_by(Project.created_at.desc())
    )
    projects = result.scalars().all()

    items = []
    for p in projects:
        # アップロード数と最終アップロード日
        upload_result = await db.execute(
            select(func.count(Upload.id), func.max(Upload.created_at))
            .where(Upload.project_id == p.id)
        )
        count, last_upload = upload_result.one()
        items.append(ProjectListItem(
            id=p.id,
            name=p.name,
            description=p.description,
            upload_count=count or 0,
            last_uploaded_at=last_upload,
            created_at=p.created_at,
        ))

    return {"items": items, "total": len(items)}


@router.get("/{project_id}", response_model=ProjectDetail)
async def get_project(
    project_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Project)
        .options(selectinload(Project.uploads))
        .where(Project.id == project_id, Project.user_id == current_user.id)
    )
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(
            status_code=404,
            detail={"code": "PROJECT_NOT_FOUND", "message": "プロジェクトが見つかりません。"},
        )

    uploads = sorted(project.uploads, key=lambda u: u.created_at, reverse=True)
    return ProjectDetail(
        id=project.id,
        name=project.name,
        description=project.description,
        ga4_property_id=project.ga4_property_id,
        created_at=project.created_at,
        uploads=[
            UploadSummary(
                id=u.id,
                csv_type=u.csv_type,
                filename=u.filename,
                status=u.status,
                period_start=str(u.period_start) if u.period_start else None,
                period_end=str(u.period_end) if u.period_end else None,
                row_count=u.row_count,
                created_at=u.created_at,
            )
            for u in uploads
        ],
    )
