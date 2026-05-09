import os
from typing import List

from pydantic import BaseModel
from pydantic import ConfigDict


def _parse_cors_origins() -> List[str]:
    raw_value = os.getenv("CORS_ORIGINS", "").strip()
    if not raw_value:
        return ["*"]

    origins = [item.strip() for item in raw_value.split(",") if item.strip()]
    return origins or ["*"]


class Settings(BaseModel):
    """Application settings for the backend service."""

    project_name: str = "AI Resume Analyzer Backend"
    version: str = "0.1.0"
    api_prefix: str = "/api"
    cors_allow_origins: List[str] = _parse_cors_origins()
    cors_allow_credentials: bool = True
    cors_allow_methods: List[str] = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
    cors_allow_headers: List[str] = ["*"]
    ai_api_key: str = os.getenv("AI_API_KEY", "")
    ai_model_name: str = os.getenv("AI_MODEL_NAME", "")
    ai_base_url: str = os.getenv("AI_BASE_URL", "")
    redis_url: str = os.getenv("REDIS_URL", "")
    cache_ttl: int = int(os.getenv("CACHE_TTL", "3600"))
    cache_enabled: bool = os.getenv("CACHE_ENABLED", "true").strip().lower() not in {"0", "false", "no", "off"}

    model_config = ConfigDict(frozen=True)


settings = Settings()
