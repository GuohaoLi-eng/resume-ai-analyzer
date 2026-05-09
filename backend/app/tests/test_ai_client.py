import app.services.ai_client as ai_client
from app.services.ai_client import extract_resume_info_with_ai


def test_extract_resume_info_with_ai_returns_none_without_api_key(monkeypatch) -> None:
    monkeypatch.delenv("AI_API_KEY", raising=False)
    result = extract_resume_info_with_ai("test", {"basic": "value"})
    assert result is None


def test_extract_resume_info_with_ai_swallows_runtime_exception(monkeypatch) -> None:
    monkeypatch.setenv("AI_API_KEY", "dummy-key")

    def raise_runtime_error(*args, **kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(ai_client, "_call_ai_provider", raise_runtime_error)

    result = extract_resume_info_with_ai("text", {"basic": "value"})
    assert result is None
