import time

from app.services.cache_service import build_resume_match_cache_key
from app.services.cache_service import build_resume_parse_cache_key
from app.services.cache_service import clear_memory_cache
from app.services.cache_service import delete_cache
from app.services.cache_service import get_cache
from app.services.cache_service import set_cache
from app.config import settings


def setup_function() -> None:
    clear_memory_cache()


def test_build_resume_parse_cache_key_returns_expected_value() -> None:
    file_sha256 = "4c50912b7edadf9d49b53b66e4777956db555ba474a5aa023562eaecd79875b9"
    assert build_resume_parse_cache_key(file_sha256) == f"resume_parse:{file_sha256}"


def test_build_resume_match_cache_key_same_input_returns_same_key() -> None:
    resume_id = "4c50912b7edadf9d"
    job_description = "招聘 Python 后端开发工程师，要求熟悉 FastAPI 和 Redis"

    key1 = build_resume_match_cache_key(resume_id, job_description)
    key2 = build_resume_match_cache_key(resume_id, job_description)

    assert key1 == key2


def test_build_resume_match_cache_key_different_job_description_returns_different_key() -> None:
    resume_id = "4c50912b7edadf9d"
    key1 = build_resume_match_cache_key(resume_id, "招聘 Python 后端开发工程师")
    key2 = build_resume_match_cache_key(resume_id, "招聘 Java 后端开发工程师")

    assert key1 != key2


def test_set_cache_then_get_cache_returns_dict() -> None:
    key = "test:key"
    value = {"foo": "bar", "count": 1}

    set_cache(key, value)

    assert get_cache(key) == value


def test_delete_cache_then_get_cache_returns_none() -> None:
    key = "test:key"
    set_cache(key, {"foo": "bar"})

    delete_cache(key)

    assert get_cache(key) is None


def test_clear_memory_cache_removes_all_entries() -> None:
    set_cache("key:1", {"value": 1})
    set_cache("key:2", {"value": 2})

    clear_memory_cache()

    assert get_cache("key:1") is None
    assert get_cache("key:2") is None


def test_ttl_expired_then_get_cache_returns_none() -> None:
    key = "ttl:key"
    set_cache(key, {"value": "expired"}, ttl=1)

    time.sleep(1.1)

    assert get_cache(key) is None


def test_without_redis_url_defaults_to_memory_cache() -> None:
    assert settings.redis_url == ""

    key = "memory:key"
    value = {"mode": "memory"}
    set_cache(key, value)

    assert get_cache(key) == value


def test_get_cache_missing_key_returns_none() -> None:
    assert get_cache("missing:key") is None
