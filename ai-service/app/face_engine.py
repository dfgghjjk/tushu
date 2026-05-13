import base64
import urllib.request
from pathlib import Path

import cv2
import numpy as np

from app.config import get_settings


settings = get_settings()


class FaceEngine:
    def __init__(self) -> None:
        self.model_dir = Path(settings.model_dir)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        self.detector_path = self.model_dir / "face_detection_yunet_2023mar.onnx"
        self.recognizer_path = self.model_dir / "face_recognition_sface_2021dec.onnx"
        self._ensure_models()
        self.detector = cv2.FaceDetectorYN_create(
            str(self.detector_path),
            "",
            (320, 320),
            score_threshold=0.85,
            nms_threshold=0.3,
            top_k=5000,
        )
        self.recognizer = cv2.FaceRecognizerSF_create(str(self.recognizer_path), "")

    def _download_if_missing(self, target: Path, url: str) -> None:
        if target.exists():
            return
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=180) as response, target.open("wb") as output_file:
            output_file.write(response.read())

    def _ensure_models(self) -> None:
        self._download_if_missing(self.detector_path, settings.yunet_model_url)
        self._download_if_missing(self.recognizer_path, settings.sface_model_url)

    @staticmethod
    def decode_image(image_base64: str) -> np.ndarray:
        payload = image_base64.split(",", maxsplit=1)[1] if "," in image_base64 else image_base64
        image_bytes = base64.b64decode(payload)
        np_buffer = np.frombuffer(image_bytes, dtype=np.uint8)
        image = cv2.imdecode(np_buffer, cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError("Could not decode image.")
        return image

    def extract(self, image_base64: str) -> dict:
        image = self.decode_image(image_base64)
        height, width = image.shape[:2]
        self.detector.setInputSize((width, height))
        _, faces = self.detector.detect(image)
        if faces is None or len(faces) == 0:
            raise ValueError("No face detected.")

        primary_face = sorted(faces, key=lambda row: float(row[2] * row[3] * row[14]), reverse=True)[0]
        aligned_face = self.recognizer.alignCrop(image, primary_face)
        feature = self.recognizer.feature(aligned_face).flatten().astype(np.float32)
        feature /= np.linalg.norm(feature) + 1e-12
        bbox = [float(primary_face[0]), float(primary_face[1]), float(primary_face[2]), float(primary_face[3])]

        return {
            "embedding": feature.tolist(),
            "quality_score": float(primary_face[14]),
            "face_count": int(len(faces)),
            "bbox": bbox,
            "model_version": "opencv_yunet_sface",
        }


face_engine = FaceEngine()
