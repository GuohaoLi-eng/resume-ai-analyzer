import pymupdf
from fastapi.testclient import TestClient
from app.main import app
from app.routers.resume_router import RESUME_STORE
from app.services.cache_service import clear_memory_cache

client = TestClient(app)
EXPECTED_SECTION_KEYS = {"basic", "education", "work_experience", "projects", "skills", "self_evaluation", "others"}
EXPECTED_KEY_INFO_KEYS = {"name", "phone", "email", "address", "job_intention", "expected_salary", "years_of_experience", "education", "projects", "skills"}
EXPECTED_JOB_ANALYSIS_KEYS = {"required_skills", "preferred_skills", "education_requirement", "experience_requirement", "responsibilities", "domain_keywords"}
EXPECTED_MATCH_SCORE_KEYS = {"total", "skill_match", "experience_relevance", "education_fit", "project_relevance", "ai_score"}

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

def test_health_returns_200() -> None:
    response = client.get("/health")
    assert response.status_code == 200

def test_health_returns_ok_status() -> None:
    response = client.get("/health")
    assert response.json() == {"status": "ok"}

def test_upload_pdf_returns_200_and_expected_fields() -> None:
    pdf_bytes = create_test_pdf_bytes([
        "John Zhang\nPhone: 13800138000\nEmail: test@example.com\nAddress: Shanghai\nJob Intention: Python Backend Engineer\nExpected Salary: 20k\nWork Experience: 5 years\n\nEducation\nJilin University Bachelor",
        "Project Experience\nResume AI Analyzer\nBuilt backend with Python FastAPI Redis MySQL\n\nSkills\nPython FastAPI Redis MySQL",
    ])
    response = client.post("/api/resumes/upload", files={"file": ("test_resume.pdf", pdf_bytes, "application/pdf")})
    assert response.status_code == 200
    body = response.json()
    assert body["resume_id"] and len(body["resume_id"]) == 16
    assert body["filename"] == "test_resume.pdf"
    assert body["file_sha256"] and len(body["file_sha256"]) == 64
    assert "parse_result" in body and "key_info" in body and body["cache_hit"] is False
    parse_result = body["parse_result"]
    assert isinstance(parse_result["raw_text"], str)
    assert isinstance(parse_result["cleaned_text"], str)
    assert isinstance(parse_result["sections"], dict)
    assert parse_result["page_count"] == 2
    assert isinstance(parse_result["text_length"], int)
    assert isinstance(parse_result["cleaned_text_length"], int)
    assert set(parse_result["sections"].keys()) == EXPECTED_SECTION_KEYS
    key_info = body["key_info"]
    assert set(key_info.keys()) == EXPECTED_KEY_INFO_KEYS
    assert isinstance(key_info["education"], list)
    assert isinstance(key_info["projects"], list)
    assert isinstance(key_info["skills"], list)
    assert body["message"] == "resume parsed successfully"

def test_upload_pdf_key_info_contains_expected_fields() -> None:
    pdf_bytes = create_test_pdf_bytes(["John Zhang\nPhone: 13800138000\nEmail: test@example.com\nAddress: Shenzhen\nJob Intention: Backend Engineer\nExpected Salary: 15k-20k\nWork Experience: 3 years\n\nEducation\nJilin University Bachelor\n\nProject Experience\nResume Parser\nBuilt with Python FastAPI\n\nSkills\nPython FastAPI MySQL"])
    response = client.post("/api/resumes/upload", files={"file": ("resume_key_info.pdf", pdf_bytes, "application/pdf")})
    assert response.status_code == 200
    key_info = response.json()["key_info"]
    for key in EXPECTED_KEY_INFO_KEYS:
        assert key in key_info

def test_upload_pdf_parse_result_contains_required_section_keys() -> None:
    pdf_bytes = create_test_pdf_bytes(["John Zhang\nPhone: 13800138000\nEmail: test@example.com\n\nSummary\nBackend Engineer"])
    response = client.post("/api/resumes/upload", files={"file": ("resume_sections.pdf", pdf_bytes, "application/pdf")})
    assert response.status_code == 200
    assert set(response.json()["parse_result"]["sections"].keys()) == EXPECTED_SECTION_KEYS

def test_upload_same_pdf_twice_hits_parse_cache_and_keeps_same_resume_id() -> None:
    pdf_bytes = create_test_pdf_bytes([
        "John Zhang\nPhone: 13800138000\nEmail: test@example.com\nAddress: Shanghai\nJob Intention: Python Backend Engineer\nExpected Salary: 20k\nWork Experience: 3 years\n\nEducation\nJilin University Bachelor",
        "Project Experience\nResume AI Analyzer\n使用 Python FastAPI Redis MySQL 进行后端接口开发和系统性能优化\n\nSkills\nPython FastAPI Redis MySQL",
    ])
    first_response = client.post("/api/resumes/upload", files={"file": ("same_resume.pdf", pdf_bytes, "application/pdf")})
    second_response = client.post("/api/resumes/upload", files={"file": ("same_resume.pdf", pdf_bytes, "application/pdf")})
    assert first_response.status_code == 200 and second_response.status_code == 200
    first_body = first_response.json()
    second_body = second_response.json()
    assert first_body["cache_hit"] is False and second_body["cache_hit"] is True
    assert first_body["resume_id"] == second_body["resume_id"]
    assert second_body["parse_result"]["raw_text"]
    assert isinstance(second_body["key_info"]["skills"], list)

def test_upload_non_pdf_returns_400() -> None:
    response = client.post("/api/resumes/upload", files={"file": ("notes.txt", b"plain text content", "text/plain")})
    assert response.status_code == 400
    assert response.json()["detail"] == "Only PDF files are supported"

def test_get_resume_detail_after_upload_returns_parse_result_and_key_info() -> None:
    pdf_bytes = create_test_pdf_bytes(["John Zhang\nPhone: 13800138000\nEmail: test@example.com\nAddress: Shanghai\nEducation\nJilin University Bachelor\n\nSkills\nPython FastAPI"])
    upload_response = client.post("/api/resumes/upload", files={"file": ("detail.pdf", pdf_bytes, "application/pdf")})
    resume_id = upload_response.json()["resume_id"]
    response = client.get(f"/api/resumes/{resume_id}")
    assert response.status_code == 200
    body = response.json()
    assert body["resume_id"] == resume_id
    assert set(body["parse_result"]["sections"].keys()) == EXPECTED_SECTION_KEYS
    assert set(body["key_info"].keys()) == EXPECTED_KEY_INFO_KEYS

def test_match_endpoint_returns_job_analysis_and_match_result() -> None:
    response = client.post("/api/resumes/mock_resume_id/match", json={"job_description": "招聘 Python 后端开发工程师，要求熟悉 FastAPI、Redis、MySQL，负责后端接口开发和系统性能优化。有 Serverless 和阿里云函数计算经验优先。本科及以上学历，3年以上后端开发经验。"})
    assert response.status_code == 200
    body = response.json()
    assert body["resume_id"] == "mock_resume_id" and body["job_description"]
    assert set(body["job_analysis"].keys()) == EXPECTED_JOB_ANALYSIS_KEYS
    assert set(body["job_analysis"]["required_skills"]) >= {"Python", "FastAPI", "Redis", "MySQL"}
    assert "Serverless" in body["job_analysis"]["preferred_skills"]
    assert body["job_analysis"]["education_requirement"] == "本科及以上"
    assert body["job_analysis"]["experience_requirement"] == "3年以上"
    assert isinstance(body["job_analysis"]["responsibilities"], list)
    assert isinstance(body["job_analysis"]["domain_keywords"], list)
    assert any("后端开发" in item for item in body["job_analysis"]["domain_keywords"])
    assert body["cache_hit"] is False
    match_result = body["match_result"]
    assert set(match_result["score"].keys()) == EXPECTED_MATCH_SCORE_KEYS
    assert 0 <= match_result["score"]["total"] <= 100
    assert match_result["reason"] and "学历" in match_result["reason"]
    assert isinstance(match_result["suggestions"], list)
    assert all(isinstance(item, str) for item in match_result["suggestions"])

def test_match_same_resume_and_same_job_description_hits_cache() -> None:
    pdf_bytes = create_test_pdf_bytes([
        "John Zhang\nPhone: 13800138000\nEmail: test@example.com\nAddress: Shanghai\nJob Intention: Python Backend Engineer\nExpected Salary: 20k\nWork Experience: 3 years\n\nEducation\nJilin University Bachelor",
        "Project Experience\nResume AI Analyzer\n使用 Python FastAPI Redis MySQL 进行后端接口开发和系统性能优化\n\nSkills\nPython FastAPI Redis MySQL",
    ])
    upload_response = client.post("/api/resumes/upload", files={"file": ("real_resume.pdf", pdf_bytes, "application/pdf")})
    resume_id = upload_response.json()["resume_id"]
    job_description = "招聘 Python 后端开发工程师，要求熟悉 FastAPI、Redis、MySQL，有 Serverless 经验优先。"
    first_match = client.post(f"/api/resumes/{resume_id}/match", json={"job_description": job_description})
    second_match = client.post(f"/api/resumes/{resume_id}/match", json={"job_description": job_description})
    assert first_match.status_code == 200 and second_match.status_code == 200
    assert first_match.json()["cache_hit"] is False and second_match.json()["cache_hit"] is True
    assert first_match.json()["match_result"]["score"]["total"] == second_match.json()["match_result"]["score"]["total"]

def test_match_different_job_description_does_not_hit_same_cache() -> None:
    pdf_bytes = create_test_pdf_bytes([
        "John Zhang\nPhone: 13800138000\nEmail: test@example.com\nAddress: Shanghai\nJob Intention: Python Backend Engineer\nExpected Salary: 20k\nWork Experience: 3 years\n\nEducation\nJilin University Bachelor",
        "Project Experience\nResume AI Analyzer\n使用 Python FastAPI Redis MySQL 进行后端接口开发和系统性能优化\n\nSkills\nPython FastAPI Redis MySQL",
    ])
    upload_response = client.post("/api/resumes/upload", files={"file": ("real_resume.pdf", pdf_bytes, "application/pdf")})
    resume_id = upload_response.json()["resume_id"]
    first_match = client.post(f"/api/resumes/{resume_id}/match", json={"job_description": "招聘 Python 后端开发工程师，要求熟悉 FastAPI、Redis、MySQL，有 Serverless 经验优先。"})
    second_match = client.post(f"/api/resumes/{resume_id}/match", json={"job_description": "招聘 Java 后端开发工程师，要求熟悉 Spring Boot、MySQL、Redis。"})
    assert first_match.status_code == 200 and second_match.status_code == 200
    assert first_match.json()["cache_hit"] is False and second_match.json()["cache_hit"] is False

def test_match_endpoint_returns_404_for_unknown_resume_id() -> None:
    response = client.post("/api/resumes/nonexistent_resume_id/match", json={"job_description": "招聘 Python 后端开发工程师"})
    assert response.status_code == 404
    assert response.json()["detail"] == "Resume not found"

def test_upload_then_match_with_real_resume_id_succeeds() -> None:
    pdf_bytes = create_test_pdf_bytes([
        "John Zhang\nPhone: 13800138000\nEmail: test@example.com\nAddress: Shanghai\nJob Intention: Python Backend Engineer\nExpected Salary: 20k\nWork Experience: 3 years\n\nEducation\nJilin University Bachelor",
        "Project Experience\nResume AI Analyzer\n使用 Python FastAPI Redis MySQL 进行后端接口开发和系统性能优化\n\nSkills\nPython FastAPI Redis MySQL",
    ])
    upload_response = client.post("/api/resumes/upload", files={"file": ("real_resume.pdf", pdf_bytes, "application/pdf")})
    assert upload_response.status_code == 200
    resume_id = upload_response.json()["resume_id"]
    match_response = client.post(f"/api/resumes/{resume_id}/match", json={"job_description": "招聘 Python 后端开发工程师，要求熟悉 FastAPI、Redis、MySQL，有 Serverless 经验优先。"})
    assert match_response.status_code == 200
    body = match_response.json()
    assert body["resume_id"] == resume_id
    assert "job_analysis" in body and "match_result" in body
    assert 0 <= body["match_result"]["score"]["total"] <= 100
    assert isinstance(body["match_result"]["suggestions"], list)
    assert body["match_result"]["reason"]
