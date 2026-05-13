import httpx

from app.core.config import get_settings


class AIServiceError(RuntimeError):
    """Raised when the AI service cannot process a request."""

    def __init__(self, message: str, status_code: int = 503) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _extract_error_detail(response: httpx.Response) -> str:
    try:
        payload = response.json()
    except ValueError:
        payload = None

    if isinstance(payload, dict):
        detail = payload.get("detail")
        if isinstance(detail, str) and detail.strip():
            return detail
    return f"AI service returned HTTP {response.status_code}."


class AIClient:
    def __init__(self) -> None:
        self.base_url = get_settings().ai_service_url.rstrip("/")

    def extract_feature(self, image_base64: str) -> dict:
        try:
            response = httpx.post(
                f"{self.base_url}/extract",
                json={"image_base64": image_base64},
                timeout=30.0,
                trust_env=False,
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code
            detail = _extract_error_detail(exc.response)
            if 400 <= status_code < 500:
                raise AIServiceError(detail, status_code=status_code) from exc
            raise AIServiceError("AI service is temporarily unavailable.", status_code=503) from exc
        except httpx.RequestError as exc:
            raise AIServiceError("AI service is temporarily unavailable.", status_code=503) from exc
        except httpx.HTTPError as exc:
            raise AIServiceError("AI service request failed.", status_code=503) from exc
        return response.json()


ai_client = AIClient()
