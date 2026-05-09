import pymupdf
from fastapi.testclient import TestClient

from app.main import app
from app.routers.resume_router import RESUME_STORE
from app.services.cache_service import clear_memory_cache

client = TestClient(app)

EXPECTED_SECTION_KEYS = {
    "basic",
    "education",
    "work_experience",
    "projects",
    "skills",
    "self_evaluation",
    "others",
}

EXPECTED_JOB_ANALYSIS_KEYS = {
    "required_skills",
    "preferred_skills",
    "education_requirement",
    "experience_requirement",
    "responsibilities",
    "domain_keywords",
}

EXPECTED_MATCH_SCORE_KEYS = {
    "total",
    "skill_match",
    "experience_relevance",
    "education_fit",
    "project_relevance",
    "ai_score",
}


def setup_function() -> None:
    clear_memory_cache()
    RESUME_STORE.clear()


def create_test_pdf_bytes(pages: list[str]) -> bytes:
    document = pymupdf.open()
    for text in pages:
        page = document.new_page()
        page.insert_text((72, 72), text)

    pdf_bytes = document.tobytes()
    document.close()
    return pdf_bytes


def test_full_resume_api_integration_flow() -> None:
    pdf_bytes = create_test_pdf_bytes([
        "John Zhang\nPhone: 13800138000\nEmail: test@example.com\nAddress: Shanghai\nJob Intention: Python Backend Engineer\nExpected Salary: 20k\nWork Experience: 3 years\n\nEducation\nJilin University Bachelor",
        "Project Experience\nResume AI Analyzer\n使用 Python FastAPI Redis MySQL 进行后端接口开发和系统性能优化\n\nSkills\nPython FastAPI Redis MySQL",
    ])
    job_description = "招聘 Python 后端开发工程师，要求熟悉 FastAPI、Redis、MySQL，负责后端接口开发和系统性能优化。有 Serverless 和阿里云函数计算经验优先。本科及以上学历，3年以上后端开发经验。"

    first_upload = client.post(
        "/api/resumes/upload",
        files={"file": ("integration.pdf", pdf_bytes, "application/pdf")},
    )
    assert first_upload.status_code == 200
    upload_body = first_upload.json()
    resume_id = upload_body["resume_id"]

    assert resume_id
    assert upload_body["cache_hit"] is False
    assert set(upload_body["parse_result"]["sections"].keys()) == EXPECTED_SECTION_KEYS

    detail_response = client.get(f"/api/resumes/{resume_id}")
    assert detail_response.status_code == 200
    detail_body = detail_response.json()
    assert detail_body["resume_id"] == resume_id
    assert "parse_result" in detail_body
    assert "key_info" in detail_body
    assert detail_body["parse_result"]["raw_text"]

    first_match = client.post(
        f"/api/resumes/{resume_id}/match",
        json={"job_description": job_description},
    )
    assert first_match.status_code == 200
    first_match_body = first_match.json()
    assert first_match_body["resume_id"] == resume_id
    assert set(first_match_body["job_analysis"].keys()) == EXPECTED_JOB_ANALYSIS_KEYS
    assert "match_result" in first_match_body
    assert set(first_match_body["match_result"]["score"].keys()) == EXPECTED_MATCH_SCORE_KEYS
    assert 0 <= first_match_body["match_result"]["score"]["total"] <= 100
    assert first_match_body["cache_hit"] is False

    second_upload = client.post(
        "/api/resumes/upload",
        files={"file": ("integration.pdf", pdf_bytes, "application/pdf")},
    )
    assert second_upload.status_code == 200
    second_upload_body = second_upload.json()
    assert second_upload_body["resume_id"] == resume_id
    assert second_upload_body["cache_hit"] is True

    second_match = client.post(
        f"/api/resumes/{resume_id}/match",
        json={"job_description": job_description},
    )
    assert second_match.status_code == 200
    second_match_body = second_match.json()
    assert second_match_body["cache_hit"] is True
    assert second_match_body["job_analysis"] == first_match_body["job_analysis"]
    assert second_match_body["match_result"] == first_match_body["match_result"]
