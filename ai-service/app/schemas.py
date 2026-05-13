from pydantic import BaseModel


class ExtractRequest(BaseModel):
    image_base64: str


class ExtractResponse(BaseModel):
    embedding: list[float]
    quality_score: float
    face_count: int
    bbox: list[float]
    model_version: str
