from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import ORMBaseModel


class FaceRegisterRequest(BaseModel):
    employee_id: int
    image_base64: str
    sample_count: int = 1


class FaceProfileOut(ORMBaseModel):
    id: int
    employee_id: int
    feature_version: str
    sample_count: int
    quality_score: float
    encrypted_flag: bool
    updated_at: datetime


class RecognitionPreview(BaseModel):
    matched: bool
    employee_id: int | None = None
    employee_name: str | None = None
    employee_no: str | None = None
    similarity_score: float
    quality_score: float
    model_version: str | None = None
    message: str
