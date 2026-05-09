import re
from typing import Any

_DEGREE_LEVELS = {"大专": 1, "专科": 1, "本科": 2, "学士": 2, "硕士": 3, "研究生": 3, "博士": 4}


def _safe_dict(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def _safe_list(value: Any) -> list:
    return value if isinstance(value, list) else []


def _clamp(value: float | int) -> int:
    return max(0, min(100, round(float(value))))


def _norm(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip().lower()


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        text = str(item or "").strip()
        key = _norm(text)
        if key and key not in seen:
            seen.add(key)
            result.append(text)
    return result


def _empty_result() -> dict:
    return {
        "matched_keywords": [],
        "missing_keywords": [],
        "score": {
            "total": 0,
            "skill_match": 0,
            "experience_relevance": 0,
            "education_fit": 0,
            "project_relevance": 0,
            "ai_score": 0,
        },
        "reason": "",
        "suggestions": [],
    }


def _extract_years(text: Any) -> float | None:
    match = re.search(r"(\d+(?:\.\d+)?)", str(text or ""))
    return float(match.group(1)) if match else None


def _parse_exp_req(text: Any) -> dict:
    value = str(text or "").replace(" ", "")
    if not value:
        return {"type": "empty"}
    if "不限经验" in value:
        return {"type": "unlimited"}
    if "应届生" in value:
        return {"type": "graduate"}
    if "有相关项目经验" in value:
        return {"type": "project"}
    m = re.search(r"(\d+(?:\.\d+)?)\s*[-~至]\s*(\d+(?:\.\d+)?)\s*年", value)
    if m:
        return {"type": "range", "min": float(m.group(1)), "max": float(m.group(2))}
    m = re.search(r"(\d+(?:\.\d+)?)\s*年以上", value)
    if m:
        return {"type": "min", "min": float(m.group(1))}
    m = re.search(r"(\d+(?:\.\d+)?)\s*年", value)
    if m:
        years = float(m.group(1))
        return {"type": "range", "min": years, "max": years}
    return {"type": "other"}


def _calc_skill_match(resume_info: dict, job_analysis: dict) -> tuple[int, list[str], list[str]]:
    resume_skills = _dedupe(_safe_list(resume_info.get("skills")))
    required = _dedupe(_safe_list(job_analysis.get("required_skills")))
    preferred = _dedupe(_safe_list(job_analysis.get("preferred_skills")))
    resume_keys = {_norm(x) for x in resume_skills}

    matched_required = [x for x in required if _norm(x) in resume_keys]
    matched_preferred = [x for x in preferred if _norm(x) in resume_keys]
    missing = _dedupe([x for x in required if _norm(x) not in resume_keys] + [x for x in preferred if _norm(x) not in resume_keys])
    matched = _dedupe(matched_required + matched_preferred)

    if required:
        required_score = len(matched_required) / len(required) * 100
        preferred_bonus = len(matched_preferred) / len(preferred) * 10 if preferred else 0
        score = min(100, required_score + preferred_bonus)
    elif preferred:
        score = len(matched_preferred) / len(preferred) * 80
    else:
        score = 0
    return _clamp(score), matched, missing


def _calc_experience(resume_info: dict, job_analysis: dict) -> int:
    req = _parse_exp_req(job_analysis.get("experience_requirement"))
    years = _extract_years(resume_info.get("years_of_experience"))
    has_projects = bool(_safe_list(resume_info.get("projects")))

    if req["type"] == "empty":
        return 60
    if req["type"] == "unlimited":
        return 100
    if req["type"] == "graduate":
        return 100 if years is None or years < 1 else 80
    if req["type"] == "project":
        return 85 if has_projects else 70 if years and years > 0 else 50
    if req["type"] == "min":
        min_years = req["min"]
        if years is None:
            return 60 if has_projects else 40
        if years >= min_years:
            return 100
        if years >= max(min_years - 1, 0):
            return 75
        return 50 if years > 0 else 40
    if req["type"] == "range":
        if years is None:
            return 60 if has_projects else 40
        if req["min"] <= years <= req["max"]:
            return 100
        if years > req["max"]:
            return 85
        return 60
    return 60 if years is not None or has_projects else 40


def _highest_degree(education: list[dict]) -> int:
    highest = 0
    for item in education:
        degree = str(_safe_dict(item).get("degree", ""))
        for word, level in _DEGREE_LEVELS.items():
            if word in degree:
                highest = max(highest, level)
    return highest


def _required_degree(text: Any) -> int | None:
    value = str(text or "")
    if not value.strip():
        return None
    if "博士" in value:
        return 4
    if "硕士" in value or "研究生" in value:
        return 3
    if "本科" in value or "学士" in value:
        return 2
    if "大专" in value or "专科" in value:
        return 1
    return None


def _calc_education(resume_info: dict, job_analysis: dict) -> int:
    need = _required_degree(job_analysis.get("education_requirement"))
    if need is None:
        return 60
    have = _highest_degree(_safe_list(resume_info.get("education")))
    if need == 1:
        return 100 if have >= 1 else 50
    if need == 2:
        return 100 if have >= 2 else 70 if have == 1 else 40
    if need == 3:
        return 100 if have >= 3 else 70 if have == 2 else 50 if have == 1 else 40
    return 100 if have >= 4 else 75 if have == 3 else 50 if have == 2 else 40


def _project_text(projects: list[dict]) -> str:
    parts: list[str] = []
    for item in projects:
        data = _safe_dict(item)
        techs = " ".join(str(x).strip() for x in _safe_list(data.get("technologies")) if str(x).strip())
        for field in (data.get("name", ""), data.get("description", ""), techs, data.get("responsibilities", "")):
            text = str(field or "").strip()
            if text:
                parts.append(text)
    return "\n".join(parts)


def _hit_count(text: str, keywords: list[str]) -> int:
    base = _norm(text)
    return sum(1 for item in _dedupe(keywords) if _norm(item) and _norm(item) in base)


def _calc_project(resume_info: dict, job_analysis: dict) -> int:
    projects = _safe_list(resume_info.get("projects"))
    if not projects:
        return 0
    text = _project_text(projects)
    if not text.strip():
        return 40

    required = _dedupe(_safe_list(job_analysis.get("required_skills")))
    domain = _dedupe(_safe_list(job_analysis.get("domain_keywords")))
    responsibilities = _dedupe(_safe_list(job_analysis.get("responsibilities")))

    score = 40.0
    if required:
        score += _hit_count(text, required) / len(required) * 30
    if domain:
        score += _hit_count(text, domain) / len(domain) * 20
    if responsibilities:
        score += _hit_count(text, responsibilities) / len(responsibilities) * 10
    return _clamp(score)


def _join(items: list[str]) -> str:
    return "、".join(items)


def _reason(matched: list[str], missing: list[str], score: dict, job_analysis: dict) -> str:
    req_edu = str(job_analysis.get("education_requirement", "") or "")
    req_exp = str(job_analysis.get("experience_requirement", "") or "")
    skill = f"候选人与岗位核心技能匹配度较高，已匹配{_join(matched)}等技能" if matched else "候选人与岗位核心技能匹配信息有限"
    miss = f"；缺少或未明显体现{_join(missing)}相关能力" if missing else "；候选人与岗位核心技能匹配较完整"
    edu = "岗位未设置明确学历要求" if not req_edu else (f"学历满足{req_edu}要求" if score["education_fit"] >= 100 else f"学历与{req_edu}要求基本匹配" if score["education_fit"] >= 70 else f"学历与{req_edu}要求存在一定差距")
    exp = "岗位经验要求不明确" if not req_exp else (f"工作经验较好满足{req_exp}要求" if score["experience_relevance"] >= 90 else f"工作经验与{req_exp}要求基本匹配" if score["experience_relevance"] >= 70 else f"工作经验与{req_exp}要求存在差距")
    proj = "项目经历与岗位职责相关性较高" if score["project_relevance"] >= 80 else "项目经历与岗位有一定相关性" if score["project_relevance"] >= 60 else "项目经历相关性一般，需进一步确认项目深度" if score["project_relevance"] > 0 else "项目经历相关信息较少"
    return f"{skill}{miss}；{edu}；{exp}；{proj}。"


def _suggestions(missing: list[str], score: dict) -> list[str]:
    items: list[str] = []
    if missing:
        items.append(f"建议面试时重点确认候选人是否具备{_join(missing[:6])}相关经验")
    if score["experience_relevance"] < 70:
        items.append("建议进一步确认候选人的实际工作年限和项目深度")
    if score["project_relevance"] < 70:
        items.append("建议重点考察候选人项目经历与岗位职责的匹配程度")
    if score["education_fit"] < 70:
        items.append("建议确认候选人的学历背景是否满足岗位硬性要求")
    if score["total"] >= 85:
        items.append("候选人与岗位匹配度较高，可优先进入面试环节")
    return items or ["建议结合技术面试进一步核实候选人的综合岗位匹配度"]


def calculate_match_score(resume_info: dict, job_analysis: dict) -> dict:
    resume_info = _safe_dict(resume_info)
    job_analysis = _safe_dict(job_analysis)
    result = _empty_result()

    skill_match, matched, missing = _calc_skill_match(resume_info, job_analysis)
    experience_relevance = _calc_experience(resume_info, job_analysis)
    education_fit = _calc_education(resume_info, job_analysis)
    project_relevance = _calc_project(resume_info, job_analysis)
    ai_score = _clamp(skill_match * 0.6 + project_relevance * 0.4)
    total = _clamp(skill_match * 0.40 + experience_relevance * 0.25 + project_relevance * 0.20 + education_fit * 0.10 + ai_score * 0.05)

    result["matched_keywords"] = matched
    result["missing_keywords"] = missing
    result["score"] = {
        "total": total,
        "skill_match": skill_match,
        "experience_relevance": _clamp(experience_relevance),
        "education_fit": _clamp(education_fit),
        "project_relevance": _clamp(project_relevance),
        "ai_score": ai_score,
    }
    result["reason"] = _reason(matched, missing, result["score"], job_analysis)
    result["suggestions"] = _suggestions(missing, result["score"])
    return result
