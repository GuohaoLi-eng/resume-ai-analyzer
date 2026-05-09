from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_200() -> None:
    response = client.get("/health")
    assert response.status_code == 200


def test_health_returns_ok_status() -> None:
    response = client.get("/health")
    assert response.json() == {"status": "ok"}


def test_match_endpoint_accepts_job_description() -> None:
    response = client.post(
        "/api/resumes/mock_resume_id/match",
        json={
            "job_description": "招聘 Python 后端开发工程师，要求熟悉 FastAPI、Redis、MySQL。",
        },
    )

    assert response.status_code == 200
    body = response.json()

    assert body["resume_id"] == "mock_resume_id"
    assert "job_analysis" in body
    assert "match_result" in body

    match_result = body["match_result"]
    assert "matched_keywords" in match_result
    assert "missing_keywords" in match_result
    assert "score" in match_result
    assert "reason" in match_result
    assert "suggestions" in match_result

    score = match_result["score"]
    assert "total" in score
    assert "skill_match" in score
    assert "experience_relevance" in score
    assert "education_fit" in score
    assert "project_relevance" in score
    assert "ai_score" in score

    assert 0 <= score["total"] <= 100
    assert 0 <= score["skill_match"] <= 100
    assert 0 <= score["experience_relevance"] <= 100
    assert 0 <= score["education_fit"] <= 100
    assert 0 <= score["project_relevance"] <= 100
    assert 0 <= score["ai_score"] <= 100

    assert isinstance(match_result["matched_keywords"], list)
    assert isinstance(match_result["missing_keywords"], list)
    assert isinstance(match_result["suggestions"], list)
    assert match_result["reason"]
