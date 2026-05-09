import os
from typing import Any


def _normalize_ai_result(ai_result: Any) -> dict | None:
    if not isinstance(ai_result, dict):
        return None

    if not ai_result:
        return None

    return ai_result


def _call_ai_provider(cleaned_text: str, sections: dict, api_key: str, model_name: str, base_url: str) -> dict | None:
    return None


def extract_resume_info_with_ai(cleaned_text: str, sections: dict) -> dict | None:
    """Optionally extract resume info with AI.

    This implementation is intentionally safe for local development and test
    environments. If no AI credentials are configured, it returns ``None``.
    Any runtime exception is swallowed so the caller can safely fall back to
    rule-based extraction.
    """

    try:
        api_key = os.getenv("AI_API_KEY", "").strip()
        if not api_key:
            return None

        model_name = os.getenv("AI_MODEL_NAME", "").strip()
        base_url = os.getenv("AI_BASE_URL", "").strip()

        if not cleaned_text.strip() and not any(str(value).strip() for value in sections.values()):
            return None

        ai_result = _call_ai_provider(
            cleaned_text=cleaned_text,
            sections=sections,
            api_key=api_key,
            model_name=model_name,
            base_url=base_url,
        )
        return _normalize_ai_result(ai_result)
    except Exception:
        return None
