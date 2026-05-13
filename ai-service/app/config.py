import os
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_MODEL_DIR = "C:/Users/Public/office-attendance-models" if os.name == "nt" else "/tmp/office-attendance-models"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Office Attendance AI Service"
    model_dir: Path = Path(os.getenv("ATTENDANCE_MODEL_DIR", DEFAULT_MODEL_DIR))
    yunet_model_url: str = (
        "https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/"
        "face_detection_yunet_2023mar.onnx"
    )
    sface_model_url: str = (
        "https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_recognition_sface/"
        "face_recognition_sface_2021dec.onnx"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
