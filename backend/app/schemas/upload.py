from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel


class UploadErrorDetail(BaseModel):
    row: Optional[int] = None
    column: Optional[str] = None
    error_code: str
    message: str
    raw_value: Optional[str] = None


class UploadResponse(BaseModel):
    upload_id: str
    status: str
    message: str


class UploadStatusResponse(BaseModel):
    id: str
    status: str
    csv_type: str
    filename: str
    period_start: Optional[date] = None
    period_end: Optional[date] = None
    row_count: Optional[int] = None
    errors: List[UploadErrorDetail] = []

    model_config = {"from_attributes": True}


class UploadErrorResponse(BaseModel):
    status: str = "error"
    message: str
    errors: List[UploadErrorDetail]
