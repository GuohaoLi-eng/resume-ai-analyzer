from app.services.job_analyzer import analyze_job_description

EXPECTED_ANALYSIS_KEYS = {
    "required_skills",
    "preferred_skills",
    "education_requirement",
    "experience_requirement",
    "responsibilities",
    "domain_keywords",
}


def test_empty_job_description_returns_complete_structure() -> None:
    result = analyze_job_description("")

    assert set(result.keys()) == EXPECTED_ANALYSIS_KEYS
    assert result == {
        "required_skills": [],
        "preferred_skills": [],
        "education_requirement": "",
        "experience_requirement": "",
        "responsibilities": [],
        "domain_keywords": [],
    }


def test_extracts_required_skills() -> None:
    result = analyze_job_description("招聘 Python 后端开发工程师，要求熟悉 FastAPI、Redis、MySQL。")

    assert set(result["required_skills"]) >= {"Python", "FastAPI", "Redis", "MySQL"}


def test_extracts_preferred_skills() -> None:
    result = analyze_job_description("有 Serverless 部署经验优先，熟悉 RAG 加分。")

    assert set(result["preferred_skills"]) >= {"Serverless", "RAG"}


def test_extracts_preferred_skills_from_priority_phrases() -> None:
    result = analyze_job_description("招聘 Java 后端开发工程师，要求熟悉 Spring Boot、MySQL、Redis，了解 Vue 优先，本科及以上学历，3年以上开发经验。")

    assert set(result["required_skills"]) >= {"Java", "Spring Boot", "MySQL", "Redis"}
    assert "Vue" in result["preferred_skills"]
    assert "Vue" not in result["required_skills"]


def test_required_and_preferred_skills_do_not_repeat() -> None:
    result = analyze_job_description("要求熟悉 Python、Redis，有 Python 经验优先，Redis 加分。")

    assert "Python" in result["required_skills"]
    assert "Redis" in result["required_skills"]
    assert "Python" not in result["preferred_skills"]
    assert "Redis" not in result["preferred_skills"]


def test_extracts_education_requirement() -> None:
    result = analyze_job_description("岗位要求：本科及以上学历，计算机相关专业优先。")

    assert result["education_requirement"] == "本科及以上"


def test_extracts_experience_requirement() -> None:
    result = analyze_job_description("要求 3 年以上后端开发经验。")

    assert result["experience_requirement"] == "3年以上"


def test_extracts_responsibilities() -> None:
    result = analyze_job_description("负责后端接口开发，参与系统架构设计，进行服务部署和性能优化。")

    responsibilities = set(result["responsibilities"])
    assert "后端接口开发" in responsibilities
    assert "系统架构设计" in responsibilities
    assert "服务部署" in responsibilities
    assert "性能优化" in responsibilities


def test_extracts_domain_keywords() -> None:
    result = analyze_job_description("AI 赋能的智能简历分析系统，需要实现简历解析、岗位匹配和后端接口开发。")

    assert set(result["domain_keywords"]) >= {"AI", "简历分析", "岗位匹配", "后端开发"}


def test_skill_matching_is_case_insensitive() -> None:
    result = analyze_job_description("招聘 python 后端开发工程师，要求熟悉 fastapi、redis、mysql。")

    assert set(result["required_skills"]) >= {"Python", "FastAPI", "Redis", "MySQL"}


def test_duplicate_skills_are_deduplicated() -> None:
    result = analyze_job_description("要求熟悉 Python、Python、Redis，熟悉 redis，掌握 PYTHON。")

    assert result["required_skills"].count("Python") == 1
    assert result["required_skills"].count("Redis") == 1
