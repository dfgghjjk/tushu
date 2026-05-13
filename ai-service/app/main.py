from fastapi import FastAPI, HTTPException, status

from app.face_engine import face_engine
from app.schemas import ExtractRequest, ExtractResponse


app = FastAPI(title="Office Attendance AI Service")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/v1/extract", response_model=ExtractResponse)
def extract_feature(payload: ExtractRequest) -> ExtractResponse:
    try:
        result = face_engine.extract(payload.image_base64)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return ExtractResponse(**result)
