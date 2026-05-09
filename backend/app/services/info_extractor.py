import re
from typing import Any

from app.services.ai_client import extract_resume_info_with_ai

KEY_INFO_TEMPLATE = {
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

SKILL_KEYWORDS = [
    "Python",
    "Java",
    "C++",
    "C",
    "Go",
    "JavaScript",
    "TypeScript",
    "React",
    "Vue",
    "FastAPI",
    "Flask",
    "Django",
    "Spring Boot",
    "MySQL",
    "PostgreSQL",
    "MongoDB",
    "Redis",
    "Docker",
    "Kubernetes",
    "Linux",
    "Git",
    "NLP",
    "LLM",
    "RAG",
    "PyTorch",
    "TensorFlow",
    "Pandas",
    "NumPy",
    "Scikit-learn",
    "FAISS",
    "Milvus",
]

DEGREE_KEYWORDS = ["博士", "硕士", "研究生", "本科", "学士", "大专"]
MAJOR_KEYWORDS = [
    "计算机科学",
    "计算机",
    "软件工程",
    "信息工程",
    "人工智能",
    "数据科学",
    "金融",
    "数学",
    "自动化",
    "电子信息",
    "通信工程",
]
RESPONSIBILITY_HINTS = ("负责", "参与", "实现", "开发", "设计", "优化", "搭建", "维护")
NAME_LABEL_PATTERN = re.compile(r"(?:姓名|Name)\s*[:：]\s*([^\n]+)", re.IGNORECASE)
PHONE_PATTERN = re.compile(r"(?<!\d)(1[3-9](?:[\s-]*\d){9})(?!\d)")
EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
ADDRESS_PATTERN = re.compile(r"(?:地址|现居地|所在地|居住地|Address)\s*[:：]\s*([^\n]+)", re.IGNORECASE)
JOB_INTENTION_PATTERN = re.compile(r"(?:求职意向|应聘岗位|目标岗位|Job Intention|Target Position)\s*[:：]\s*([^\n]+)", re.IGNORECASE)
EXPECTED_SALARY_PATTERN = re.compile(
    r"(?:期望薪资|薪资|Expected Salary)?\s*[:：]?\s*(面议|\d+\s*[kK]\s*(?:[-~至]\s*\d+\s*[kK])?(?:\s*/\s*月)?)"
)
YEARS_OF_EXPERIENCE_PATTERN = re.compile(
    r"(?:工作经验|工作年限)?\s*[:：]?\s*(\d+\s*(?:年经验|年工作经验|年以上|年))"
)
DATE_RANGE_PATTERN = re.compile(r"(\d{4}[./-]\d{1,2}|\d{4})\s*[-~至]\s*(\d{4}[./-]\d{1,2}|至今|现在)")
PROJECT_SPLIT_PATTERN = re.compile(r"\n\s*\n+")
NON_NAME_HINTS = (
    "电话",
    "手机",
    "邮箱",
    "email",
    "地址",
    "现居地",
    "所在地",
    "居住地",
    "求职意向",
    "应聘岗位",
    "目标岗位",
)


def empty_key_info() -> dict:
    return {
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


def _normalized_sections(sections: dict | None) -> dict[str, str]:
    section_keys = [
        "basic",
        "education",
        "work_experience",
        "projects",
        "skills",
        "self_evaluation",
        "others",
    ]
    safe_sections = sections if isinstance(sections, dict) else {}
    return {key: str(safe_sections.get(key, "") or "") for key in section_keys}


def _clean_value(value: str) -> str:
    return value.strip(" \t\n:：;；，,")


def _extract_name(basic_text: str) -> str:
    if not basic_text.strip():
        return ""

    labeled = NAME_LABEL_PATTERN.search(basic_text)
    if labeled:
        candidate = _clean_value(labeled.group(1).split("\n", 1)[0])
        if len(candidate) <= 20:
            return candidate

    lines = [line.strip() for line in basic_text.splitlines() if line.strip()]
    for line in lines[:3]:
        lowered = line.lower()
        if any(hint in line for hint in NON_NAME_HINTS) or any(hint in lowered for hint in ["email", "phone", "address"]):
            continue
        if len(line) > 20:
            continue
        return _clean_value(line)

    return ""


def _extract_phone(text: str) -> str:
    for match in PHONE_PATTERN.findall(text):
        normalized = re.sub(r"[^\d]", "", match)
        if len(normalized) == 11 and normalized.startswith("1"):
            return normalized
    return ""


def _extract_email(text: str) -> str:
    match = EMAIL_PATTERN.search(text)
    return match.group(0) if match else ""


def _extract_by_pattern(text: str, pattern: re.Pattern[str]) -> str:
    match = pattern.search(text)
    if not match:
        return ""
    return _clean_value(match.group(1))


def _extract_expected_salary(text: str) -> str:
    match = EXPECTED_SALARY_PATTERN.search(text)
    if not match:
        return ""
    value = _clean_value(match.group(1))
    return re.sub(r"\s+", "", value)


def _extract_years_of_experience(text: str) -> str:
    match = YEARS_OF_EXPERIENCE_PATTERN.search(text)
    if not match:
        return ""
    return re.sub(r"\s+", "", _clean_value(match.group(1)))


def _compile_skill_patterns() -> list[tuple[str, re.Pattern[str]]]:
    patterns: list[tuple[str, re.Pattern[str]]] = []
    for skill in SKILL_KEYWORDS:
        if skill == "C":
            pattern = re.compile(r"(?<![A-Za-z0-9+#])C(?![A-Za-z0-9+#])")
        elif skill == "C++":
            pattern = re.compile(r"(?<![A-Za-z0-9])C\+\+(?![A-Za-z0-9])")
        elif " " in skill:
            pattern = re.compile(rf"(?<![A-Za-z0-9]){re.escape(skill)}(?![A-Za-z0-9])", re.IGNORECASE)
        else:
            pattern = re.compile(rf"(?<![A-Za-z0-9]){re.escape(skill)}(?![A-Za-z0-9])", re.IGNORECASE)
        patterns.append((skill, pattern))
    return patterns


SKILL_PATTERNS = _compile_skill_patterns()


def _extract_skills(skills_text: str, cleaned_text: str) -> list[str]:
    combined_text = f"{skills_text}\n{cleaned_text}".strip()
    if not combined_text:
        return []

    found: list[str] = []
    seen: set[str] = set()
    for skill, pattern in SKILL_PATTERNS:
        if pattern.search(combined_text) and skill not in seen:
            found.append(skill)
            seen.add(skill)
    return found


def _extract_education(education_text: str) -> list[dict[str, str]]:
    if not education_text.strip():
        return []

    entries: list[dict[str, str]] = []
    blocks = [block.strip() for block in PROJECT_SPLIT_PATTERN.split(education_text) if block.strip()]
    if not blocks:
        blocks = [education_text.strip()]

    for block in blocks:
        school = ""
        degree = ""
        major = ""
        start_date = ""
        end_date = ""

        for line in [item.strip() for item in block.splitlines() if item.strip()]:
            if not school:
                school_match = re.search(r"([^\n，,;；]*?(?:大学|学院|University))", line, re.IGNORECASE)
                if school_match:
                    school = _clean_value(school_match.group(1))

            if not degree:
                for keyword in DEGREE_KEYWORDS:
                    if keyword in line:
                        degree = keyword
                        break

            if not major:
                label_match = re.search(r"(?:专业|Major)\s*[:：]\s*([^\n]+)", line, re.IGNORECASE)
                if label_match:
                    major = _clean_value(label_match.group(1))
                else:
                    for keyword in MAJOR_KEYWORDS:
                        if keyword in line:
                            major = keyword
                            break

            if not start_date and not end_date:
                date_match = DATE_RANGE_PATTERN.search(line)
                if date_match:
                    start_date = _clean_value(date_match.group(1))
                    end_date = _clean_value(date_match.group(2))

        entry = {
            "school": school,
            "degree": degree,
            "major": major,
            "start_date": start_date,
            "end_date": end_date,
        }
        if any(entry.values()):
            entries.append(entry)

    return entries


def _extract_project_name(block: str) -> str:
    lines = [line.strip() for line in block.splitlines() if line.strip()]
    if not lines:
        return ""

    first_line = lines[0]
    if len(first_line) <= 50:
        return first_line
    return ""


def _extract_responsibilities(block: str) -> str:
    sentences = re.split(r"[。.!?\n]", block)
    selected = [sentence.strip() for sentence in sentences if any(hint in sentence for hint in RESPONSIBILITY_HINTS)]
    return "；".join(selected[:3])


def _extract_projects(projects_text: str, cleaned_text: str) -> list[dict[str, Any]]:
    source_text = projects_text.strip()
    if not source_text:
        return []

    blocks = [block.strip() for block in PROJECT_SPLIT_PATTERN.split(source_text) if block.strip()]
    if not blocks:
        blocks = [source_text]

    projects: list[dict[str, Any]] = []
    for block in blocks:
        technologies = _extract_skills(block, cleaned_text)
        project = {
            "name": _extract_project_name(block),
            "description": block,
            "technologies": technologies,
            "responsibilities": _extract_responsibilities(block),
        }
        projects.append(project)

    return projects


def extract_by_rules(cleaned_text: str, sections: dict | None) -> dict:
    result = empty_key_info()
    safe_text = cleaned_text or ""
    safe_sections = _normalized_sections(sections)
    combined_text = "\n".join([safe_text, *safe_sections.values()]).strip()

    result["name"] = _extract_name(safe_sections["basic"])
    result["phone"] = _extract_phone(combined_text)
    result["email"] = _extract_email(combined_text)
    result["address"] = _extract_by_pattern(combined_text, ADDRESS_PATTERN)
    result["job_intention"] = _extract_by_pattern(combined_text, JOB_INTENTION_PATTERN)
    result["expected_salary"] = _extract_expected_salary(combined_text)
    result["years_of_experience"] = _extract_years_of_experience(combined_text)
    result["education"] = _extract_education(safe_sections["education"])
    result["projects"] = _extract_projects(safe_sections["projects"], safe_text)
    result["skills"] = _extract_skills(safe_sections["skills"], safe_text)
    return result


def _is_non_empty_scalar(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_non_empty_list(value: Any) -> bool:
    return isinstance(value, list) and len(value) > 0


def _merge_rule_and_ai(rule_result: dict, ai_result: dict | None) -> dict:
    merged = empty_key_info()
    if not ai_result:
        merged.update(rule_result)
        return merged

    stable_rule_fields = {"phone", "email", "expected_salary", "years_of_experience", "skills"}
    ai_preferred_fields = {"name", "address", "job_intention", "education", "projects"}

    for field in merged:
        rule_value = rule_result.get(field, merged[field])
        ai_value = ai_result.get(field)

        if field in stable_rule_fields:
            merged[field] = rule_value if (_is_non_empty_scalar(rule_value) or _is_non_empty_list(rule_value)) else ai_value or merged[field]
            continue

        if field in ai_preferred_fields:
            if isinstance(merged[field], list):
                merged[field] = ai_value if _is_non_empty_list(ai_value) else rule_value
            else:
                merged[field] = ai_value if _is_non_empty_scalar(ai_value) else rule_value
            continue

        merged[field] = rule_value

    for field, default_value in empty_key_info().items():
        value = merged.get(field)
        if isinstance(default_value, list) and not isinstance(value, list):
            merged[field] = []
        if isinstance(default_value, str) and not isinstance(value, str):
            merged[field] = ""

    return merged


def extract_key_info(cleaned_text: str, sections: dict) -> dict:
    rule_result = extract_by_rules(cleaned_text=cleaned_text or "", sections=sections or {})
    ai_result = extract_resume_info_with_ai(cleaned_text=cleaned_text or "", sections=_normalized_sections(sections))
    return _merge_rule_and_ai(rule_result, ai_result)
