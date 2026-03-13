from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    ga4_property_id: Optional[str] = None


class UploadSummary(BaseModel):
    id: str
    csv_type: str
    filename: str
    status: str
    period_start: Optional[str] = None
    period_end: Optional[str] = None
    row_count: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ProjectResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    ga4_property_id: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ProjectListItem(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    upload_count: int = 0
    last_uploaded_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ProjectDetail(ProjectResponse):
    uploads: List[UploadSummary] = []
