import pymupdf
from fastapi.testclient import TestClient

from app.main import app
from app.routers.resume_router import RESUME_STORE
from app.services.cache_service import clear_memory_cache

client = TestClient(app)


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


def test_upload_non_pdf_returns_400() -> None:
    response = client.post(
        "/api/resumes/upload",
        files={"file": ("notes.txt", b"plain text content", "text/plain")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Only PDF files are supported"


def test_upload_empty_file_returns_400() -> None:
    response = client.post(
        "/api/resumes/upload",
        files={"file": ("empty.pdf", b"", "application/pdf")},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Uploaded file is empty"


def test_get_unknown_resume_returns_404() -> None:
    response = client.get("/api/resumes/not-found-id")

    assert response.status_code == 404
    assert response.json()["detail"] == "Resume not found"


def test_match_unknown_resume_returns_404() -> None:
    response = client.post(
        "/api/resumes/not-found-id/match",
        json={"job_description": "招聘 Python 后端开发工程师"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Resume not found"


def test_empty_job_description_returns_422() -> None:
    response = client.post(
        "/api/resumes/mock_resume_id/match",
        json={"job_description": "   "},
    )

    assert response.status_code == 422


def test_health_returns_200() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_resume_summary_returns_expected_fields() -> None:
    pdf_bytes = create_test_pdf_bytes([
        "John Zhang\nPhone: 13800138000\nEmail: test@example.com\nEducation\nJilin University Bachelor\n\nProject Experience\nResume AI Analyzer\n\nSkills\nPython FastAPI Redis"
    ])

    upload_response = client.post(
        "/api/resumes/upload",
        files={"file": ("summary.pdf", pdf_bytes, "application/pdf")},
    )
    resume_id = upload_response.json()["resume_id"]

    response = client.get(f"/api/resumes/{resume_id}/summary")

    assert response.status_code == 200
    body = response.json()
    assert body["resume_id"] == resume_id
    assert "name" in body
    assert "phone" in body
    assert "email" in body
    assert isinstance(body["skills"], list)
    assert isinstance(body["education"], list)
    assert isinstance(body["project_count"], int)
    assert "cache_hit" in body
