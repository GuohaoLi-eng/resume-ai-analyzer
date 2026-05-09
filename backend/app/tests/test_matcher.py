from app.services.matcher import calculate_match_score


def test_empty_inputs_return_complete_structure() -> None:
    result = calculate_match_score({}, {})

    assert set(result.keys()) == {"matched_keywords", "missing_keywords", "score", "reason", "suggestions"}
    assert set(result["score"].keys()) == {
        "total",
        "skill_match",
        "experience_relevance",
        "education_fit",
        "project_relevance",
        "ai_score",
    }
    assert isinstance(result["matched_keywords"], list)
    assert isinstance(result["missing_keywords"], list)
    assert isinstance(result["suggestions"], list)
    assert result["reason"]


def test_required_skills_all_matched_gives_full_skill_score() -> None:
    result = calculate_match_score(
        {"skills": ["Python", "FastAPI", "Redis"]},
        {"required_skills": ["Python", "FastAPI", "Redis"]},
    )

    assert result["score"]["skill_match"] == 100
    assert result["missing_keywords"] == []


def test_partial_required_skills_match_returns_missing_keywords() -> None:
    result = calculate_match_score(
        {"skills": ["Python", "FastAPI"]},
        {"required_skills": ["Python", "FastAPI", "Redis", "MySQL"]},
    )

    assert result["score"]["skill_match"] == 50
    assert set(result["missing_keywords"]) == {"Redis", "MySQL"}


def test_preferred_skills_add_bonus_but_not_over_100() -> None:
    result = calculate_match_score(
        {"skills": ["Python", "FastAPI", "Redis"]},
        {
            "required_skills": ["Python", "FastAPI"],
            "preferred_skills": ["Redis"],
        },
    )

    assert result["score"]["skill_match"] == 100


def test_skill_matching_is_case_insensitive() -> None:
    result = calculate_match_score(
        {"skills": ["python", "fastapi"]},
        {"required_skills": ["Python", "FastAPI"]},
    )

    assert result["score"]["skill_match"] == 100
    assert set(result["matched_keywords"]) == {"Python", "FastAPI"}


def test_experience_satisfies_three_years_requirement() -> None:
    result = calculate_match_score(
        {"years_of_experience": "3年"},
        {"experience_requirement": "3年以上"},
    )

    assert result["score"]["experience_relevance"] == 100


def test_experience_below_requirement_reduces_score() -> None:
    result = calculate_match_score(
        {"years_of_experience": "1年"},
        {"experience_requirement": "3年以上"},
    )

    assert result["score"]["experience_relevance"] == 50


def test_education_meets_bachelor_requirement() -> None:
    result = calculate_match_score(
        {"education": [{"degree": "本科"}]},
        {"education_requirement": "本科及以上"},
    )

    assert result["score"]["education_fit"] == 100


def test_education_below_requirement_reduces_score() -> None:
    result = calculate_match_score(
        {"education": [{"degree": "大专"}]},
        {"education_requirement": "硕士及以上"},
    )

    assert result["score"]["education_fit"] == 50


def test_related_projects_score_higher_than_no_projects() -> None:
    job_analysis = {
        "required_skills": ["Python", "FastAPI", "Redis"],
        "domain_keywords": ["后端开发"],
        "responsibilities": ["后端接口开发"],
    }
    with_projects = calculate_match_score(
        {
            "projects": [
                {
                    "name": "Resume Analyzer",
                    "description": "Python FastAPI Redis 后端开发项目",
                    "technologies": ["Python", "FastAPI", "Redis"],
                    "responsibilities": "后端接口开发",
                }
            ]
        },
        job_analysis,
    )
    without_projects = calculate_match_score({}, job_analysis)

    assert with_projects["score"]["project_relevance"] > without_projects["score"]["project_relevance"]


def test_total_score_stays_in_valid_range() -> None:
    result = calculate_match_score(
        {
            "skills": ["Python", "FastAPI", "Redis", "MySQL"],
            "years_of_experience": "5年",
            "education": [{"degree": "本科"}],
            "projects": [{"name": "A", "description": "Python FastAPI Redis MySQL 后端开发", "technologies": ["Python"], "responsibilities": "后端接口开发"}],
        },
        {
            "required_skills": ["Python", "FastAPI", "Redis", "MySQL"],
            "preferred_skills": ["Serverless"],
            "education_requirement": "本科及以上",
            "experience_requirement": "3年以上",
            "responsibilities": ["后端接口开发"],
            "domain_keywords": ["后端开发"],
        },
    )

    assert 0 <= result["score"]["total"] <= 100


def test_reason_is_non_empty_and_suggestions_exist() -> None:
    result = calculate_match_score(
        {"skills": ["Python"]},
        {"required_skills": ["Python", "Redis"]},
    )

    assert result["reason"]
    assert isinstance(result["suggestions"], list)
    assert len(result["suggestions"]) >= 1
