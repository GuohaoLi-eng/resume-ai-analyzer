import re
from typing import Pattern

JOB_ANALYSIS_TEMPLATE = {
    "required_skills": [],
    "preferred_skills": [],
    "education_requirement": "",
    "experience_requirement": "",
    "responsibilities": [],
    "domain_keywords": [],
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
    "Serverless",
    "阿里云",
    "函数计算",
    "RESTful",
    "PDF",
    "OCR",
    "RabbitMQ",
    "Kafka",
    "ElasticSearch",
]

DOMAIN_KEYWORDS = [
    "招聘系统",
    "简历分析",
    "岗位匹配",
    "AI",
    "人工智能",
    "NLP",
    "自然语言处理",
    "大模型",
    "LLM",
    "RAG",
    "后端开发",
    "前端开发",
    "全栈开发",
    "数据分析",
    "机器学习",
    "深度学习",
    "计算机视觉",
    "Serverless",
    "云服务",
    "阿里云",
    "函数计算",
    "电商",
    "金融",
    "支付",
    "风控",
    "推荐系统",
    "搜索",
    "知识库",
    "SaaS",
    "B端系统",
    "管理系统",
]

REQUIRED_HINTS = (
    "要求",
    "熟悉",
    "熟练掌握",
    "熟练",
    "掌握",
    "需要",
    "具备",
    "使用经验",
)
TITLE_HINTS = (
    "招聘",
    "岗位",
    "工程师",
    "开发工程师",
    "后端开发",
    "前端开发",
    "全栈开发",
)
PREFERRED_HINTS = (
    "优先",
    "加分",
    "更佳",
    "加分项",
    "者优先",
)
RESPONSIBILITY_VERBS = (
    "负责",
    "参与",
    "开发",
    "设计",
    "搭建",
    "维护",
    "优化",
    "部署",
    "测试",
    "实现",
)
EDUCATION_PATTERNS = [
    re.compile(r"统招本科"),
    re.compile(r"(?:计算机|软件|人工智能|相关专业)[^，。；\n]{0,12}博士"),
    re.compile(r"(?:计算机|软件|人工智能|相关专业)[^，。；\n]{0,12}硕士及以上"),
    re.compile(r"(?:计算机|软件|人工智能|相关专业)[^，。；\n]{0,12}本科及以上"),
    re.compile(r"博士"),
    re.compile(r"硕士及以上"),
    re.compile(r"本科及以上"),
    re.compile(r"大专及以上"),
]
EXPERIENCE_PATTERNS = [
    re.compile(r"不限经验"),
    re.compile(r"应届生"),
    re.compile(r"\d+\s*[-~至]\s*\d+\s*年"),
    re.compile(r"\d+\s*年以上"),
    re.compile(r"有相关项目经验"),
]
CLAUSE_SPLIT_PATTERN = re.compile(r"[。；;\n，,]+")


def _empty_analysis() -> dict:
    return {
        "required_skills": [],
        "preferred_skills": [],
        "education_requirement": "",
        "experience_requirement": "",
        "responsibilities": [],
        "domain_keywords": [],
    }


def _normalize_text(job_description: str | None) -> str:
    return re.sub(r"\s+", " ", str(job_description or "")).strip()


def _compile_keyword_patterns(keywords: list[str]) -> list[tuple[str, Pattern[str]]]:
    patterns: list[tuple[str, Pattern[str]]] = []
    for keyword in keywords:
        escaped = re.escape(keyword)
        if keyword == "C":
            pattern = re.compile(r"(?<![A-Za-z0-9+#])C(?![A-Za-z0-9+#])")
        elif keyword == "C++":
            pattern = re.compile(r"(?<![A-Za-z0-9])C\+\+(?![A-Za-z0-9])")
        elif re.fullmatch(r"[A-Za-z0-9+\-#. ]+", keyword):
            pattern = re.compile(rf"(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])", re.IGNORECASE)
        else:
            pattern = re.compile(escaped, re.IGNORECASE)
        patterns.append((keyword, pattern))
    return patterns


SKILL_PATTERNS = _compile_keyword_patterns(SKILL_KEYWORDS)
DOMAIN_PATTERNS = _compile_keyword_patterns(DOMAIN_KEYWORDS)


def _dedupe_keep_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        if item and item not in seen:
            seen.add(item)
            result.append(item)
    return result


def _add_unique(items: list[str], value: str) -> None:
    if value and value not in items:
        items.append(value)


def _extract_skills_from_text(text: str) -> list[str]:
    matches: list[str] = []
    for skill, pattern in SKILL_PATTERNS:
        if pattern.search(text):
            matches.append(skill)
    return _dedupe_keep_order(matches)


def _extract_skill_occurrences(text: str) -> list[tuple[str, int, int]]:
    occurrences: list[tuple[str, int, int]] = []
    for skill, pattern in SKILL_PATTERNS:
        for match in pattern.finditer(text):
            occurrences.append((skill, match.start(), match.end()))
    occurrences.sort(key=lambda item: item[1])
    return occurrences


def _split_clauses(text: str) -> list[str]:
    return [clause.strip(" ：:，,；;") for clause in CLAUSE_SPLIT_PATTERN.split(text) if clause.strip(" ：:，,；;")]


def _has_required_context(clause: str) -> bool:
    return any(hint in clause for hint in REQUIRED_HINTS) or any(hint in clause for hint in TITLE_HINTS)


def _is_preferred_occurrence(clause: str, start: int, end: int) -> bool:
    left = max(0, start - 15)
    right = min(len(clause), end + 15)
    window = clause[left:right]
    return any(hint in window for hint in PREFERRED_HINTS)


def _extract_skill_candidates(text: str) -> tuple[list[str], list[str]]:
    required_candidates: list[str] = []
    preferred_candidates: list[str] = []

    for clause in _split_clauses(text):
        clause_occurrences = _extract_skill_occurrences(clause)
        if not clause_occurrences:
            continue

        clause_has_required_context = _has_required_context(clause)
        for skill, start, end in clause_occurrences:
            is_preferred = _is_preferred_occurrence(clause, start, end)
            if is_preferred:
                preferred_candidates.append(skill)
            elif clause_has_required_context:
                required_candidates.append(skill)

    required_skills = _dedupe_keep_order(required_candidates)
    required_set = set(required_skills)
    preferred_skills = [skill for skill in _dedupe_keep_order(preferred_candidates) if skill not in required_set]
    return required_skills, preferred_skills


def _extract_education_requirement(text: str) -> str:
    for pattern in EDUCATION_PATTERNS:
        match = pattern.search(text)
        if match:
            return match.group(0).replace(" ", "")
    return ""


def _extract_experience_requirement(text: str) -> str:
    for pattern in EXPERIENCE_PATTERNS:
        match = pattern.search(text)
        if match:
            return match.group(0).replace(" ", "")
    return ""


def _clean_responsibility_phrase(phrase: str) -> str:
    cleaned = phrase.strip(" ，,。；;：:")
    cleaned = re.sub(r"^(负责|参与|进行)", "", cleaned)
    cleaned = re.sub(r"^(并|和)", "", cleaned)
    return cleaned.strip(" ，,。；;：:")


def _split_responsibility_items(content: str) -> list[str]:
    items: list[str] = []
    normalized = re.sub(r"(?:以及|并负责|并进行|并完成|并参与)", "、", content)
    normalized = re.sub(r"服务部署", "、服务部署", normalized)
    normalized = re.sub(r"性能优化", "、性能优化", normalized)
    normalized = re.sub(r"系统架构设计", "、系统架构设计", normalized)
    normalized = re.sub(r"后端接口开发", "、后端接口开发", normalized)
    normalized = re.sub(r"(?:和|及)", "、", normalized)
    for part in re.split(r"[、,，]", normalized):
        candidate = _clean_responsibility_phrase(part)
        if not candidate:
            continue
        if any(verb in candidate for verb in RESPONSIBILITY_VERBS):
            for verb in RESPONSIBILITY_VERBS:
                if verb in candidate:
                    idx = candidate.find(verb)
                    candidate = candidate[idx:]
                    break
        candidate = _clean_responsibility_phrase(candidate)
        if len(candidate) >= 2:
            items.append(candidate)
    return items


def _extract_responsibilities(text: str) -> list[str]:
    if not text:
        return []

    responsibilities: list[str] = []
    clauses = [clause.strip() for clause in re.split(r"[。；;\n]+", text) if clause.strip()]
    for clause in clauses:
        if not any(verb in clause for verb in RESPONSIBILITY_VERBS):
            continue

        if "负责" in clause:
            responsibilities.extend(_split_responsibility_items(clause.split("负责", 1)[1]))
        if "参与" in clause:
            responsibilities.extend(_split_responsibility_items(clause.split("参与", 1)[1]))
        if "进行" in clause:
            responsibilities.extend(_split_responsibility_items(clause.split("进行", 1)[1]))

        for phrase in ("后端接口开发", "系统架构设计", "服务部署", "性能优化"):
            if phrase in clause:
                responsibilities.append(phrase)

    return _dedupe_keep_order(responsibilities)


def _extract_domain_keywords(text: str, required_skills: list[str], preferred_skills: list[str]) -> list[str]:
    if not text:
        return []

    keywords: list[str] = []
    for keyword, pattern in DOMAIN_PATTERNS:
        if pattern.search(text):
            keywords.append(keyword)

    if "后端" in text and "开发" in text:
        _add_unique(keywords, "后端开发")
    if "前端" in text and "开发" in text:
        _add_unique(keywords, "前端开发")
    if "全栈" in text and "开发" in text:
        _add_unique(keywords, "全栈开发")
    if "简历" in text and ("分析" in text or "解析" in text):
        _add_unique(keywords, "简历分析")
    if "岗位" in text and "匹配" in text:
        _add_unique(keywords, "岗位匹配")

    domain_skill_allowlist = {"Serverless", "阿里云", "函数计算", "NLP", "LLM", "RAG"}
    for skill in required_skills + preferred_skills:
        if skill in domain_skill_allowlist:
            keywords.append(skill)

    return _dedupe_keep_order(keywords)


def analyze_job_description(job_description: str) -> dict:
    text = _normalize_text(job_description)
    if not text:
        return _empty_analysis()

    required_skills, preferred_skills = _extract_skill_candidates(text)

    return {
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "education_requirement": _extract_education_requirement(text),
        "experience_requirement": _extract_experience_requirement(text),
        "responsibilities": _extract_responsibilities(text),
        "domain_keywords": _extract_domain_keywords(text, required_skills, preferred_skills),
    }
