from app.services.info_extractor import extract_key_info


FULL_KEY_INFO_KEYS = {
    "name",
    "phone",
    "email",
    "address",
    "job_intention",
    "expected_salary",
    "years_of_experience",
    "education",
    "projects",
    "skills",
}


def test_extract_key_info_returns_complete_structure() -> None:
    result = extract_key_info("", {})
    assert set(result.keys()) == FULL_KEY_INFO_KEYS
    assert result["education"] == []
    assert result["projects"] == []
    assert result["skills"] == []


def test_extract_phone_number() -> None:
    text = "电话：13800138000"
    result = extract_key_info(text, {"basic": text})
    assert result["phone"] == "13800138000"


def test_extract_phone_number_with_spaces_or_hyphens() -> None:
    text = "手机：138-0013-8000\n备用电话：138 0013 8000"
    result = extract_key_info(text, {"basic": text})
    assert result["phone"] == "13800138000"


def test_extract_email() -> None:
    text = "邮箱：abc_123@qq.com"
    result = extract_key_info(text, {"basic": text})
    assert result["email"] == "abc_123@qq.com"


def test_extract_name() -> None:
    sections = {"basic": "姓名：张三\n电话：13800138000"}
    result = extract_key_info(sections["basic"], sections)
    assert result["name"] == "张三"


def test_extract_address() -> None:
    text = "现居地：上海市浦东新区"
    result = extract_key_info(text, {"basic": text})
    assert result["address"] == "上海市浦东新区"


def test_extract_job_intention() -> None:
    text = "求职意向：Python 后端开发工程师"
    result = extract_key_info(text, {"basic": text})
    assert result["job_intention"] == "Python 后端开发工程师"


def test_extract_expected_salary() -> None:
    text = "期望薪资：15k-20k"
    result = extract_key_info(text, {"basic": text})
    assert result["expected_salary"] == "15k-20k"


def test_extract_years_of_experience() -> None:
    text = "工作经验：5年"
    result = extract_key_info(text, {"work_experience": text})
    assert result["years_of_experience"] == "5年"


def test_extract_skills_and_deduplicate() -> None:
    cleaned_text = "熟悉 Python、FastAPI、Redis，也了解 Python 和 MySQL"
    sections = {"skills": "Python\nFastAPI\nRedis\nPython"}
    result = extract_key_info(cleaned_text, sections)
    assert result["skills"] == ["Python", "FastAPI", "MySQL", "Redis"] or result["skills"] == ["Python", "FastAPI", "Redis", "MySQL"]
    assert len(result["skills"]) == len(set(result["skills"]))


def test_extract_education_items() -> None:
    cleaned_text = "教育背景\n吉林大学 计算机科学与技术 本科 2018-09 至 2022-06"
    sections = {"education": "吉林大学 计算机科学与技术 本科 2018-09 至 2022-06"}
    result = extract_key_info(cleaned_text, sections)
    assert len(result["education"]) == 1
    assert result["education"][0]["school"] == "吉林大学"
    assert result["education"][0]["degree"] == "本科"


def test_extract_projects_items() -> None:
    cleaned_text = "项目经历\nResume AI Analyzer\n负责后端开发，使用 Python FastAPI Redis 实现上传与解析"
    sections = {
        "projects": "Resume AI Analyzer\n负责后端开发，使用 Python FastAPI Redis 实现上传与解析"
    }
    result = extract_key_info(cleaned_text, sections)
    assert len(result["projects"]) >= 1
    assert result["projects"][0]["description"]
    assert isinstance(result["projects"][0]["technologies"], list)


def test_extract_key_info_with_empty_input() -> None:
    result = extract_key_info("", {})
    assert result == {
        "name": "",
        "phone": "",
        "email": "",
        "address": "",
        "job_intention": "",
        "expected_salary": "",
        "years_of_experience": "",
        "education": [],
        "projects": [],
        "skills": [],
    }
