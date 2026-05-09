import re

SECTION_KEYS = (
    "basic",
    "education",
    "work_experience",
    "projects",
    "skills",
    "self_evaluation",
    "others",
)

SECTION_TITLES = {
    "basic": {"基本信息", "基本资料", "个人信息", "个人资料", "联系方式", "联系信息"},
    "education": {"教育经历", "教育背景", "教育经验", "学历背景", "学习经历"},
    "work_experience": {"工作经历", "工作经验", "实习经历", "职业经历", "任职经历"},
    "projects": {"项目经历", "项目经验", "项目实践", "项目介绍", "项目"},
    "skills": {"专业技能", "技能特长", "技能清单", "技术栈", "专业能力", "掌握技能", "IT技能"},
    "self_evaluation": {"自我评价", "个人评价", "自我介绍", "个人总结", "职业优势"},
}

HEADING_HINT_PATTERN = re.compile(
    r"^(?:[\u4e00-\u9fffA-Za-z]{2,20})(?:经历|经验|背景|技能|评价|总结|介绍|信息|资料|奖项|证书|能力|优势|实践|荣誉)$"
)
TRAILING_COLON_PATTERN = re.compile(r"[:：]\s*$")


def _empty_sections() -> dict[str, str]:
    return {key: "" for key in SECTION_KEYS}



def _normalize_heading(text: str) -> str:
    return TRAILING_COLON_PATTERN.sub("", text.strip())



def _detect_section_heading(line: str) -> tuple[str | None, str]:
    stripped = line.strip()
    if not stripped:
        return None, ""

    for section, aliases in SECTION_TITLES.items():
        for alias in aliases:
            if stripped == alias or stripped == f"{alias}:" or stripped == f"{alias}：":
                return section, ""

            if stripped.startswith(f"{alias}:"):
                return section, stripped[len(alias) + 1 :].strip()

            if stripped.startswith(f"{alias}："):
                return section, stripped[len(alias) + 1 :].strip()

    normalized = _normalize_heading(stripped)
    if normalized != stripped:
        return "others", ""

    if len(stripped) <= 20 and HEADING_HINT_PATTERN.fullmatch(stripped):
        return "others", ""

    return None, ""



def _append_line(container: dict[str, list[str]], section: str, line: str) -> None:
    stripped = line.strip()
    if not stripped:
        if container[section] and container[section][-1] != "":
            container[section].append("")
        return

    container[section].append(stripped)



def _finalize_lines(lines: list[str]) -> str:
    if not lines:
        return ""

    text = "\n".join(lines).strip()
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text



def segment_resume_text(cleaned_text: str) -> dict:
    sections = _empty_sections()
    if not cleaned_text:
        return sections

    buffers: dict[str, list[str]] = {key: [] for key in SECTION_KEYS}
    current_section = "basic"

    for line in cleaned_text.split("\n"):
        detected_section, inline_content = _detect_section_heading(line)
        if detected_section is not None:
            current_section = detected_section
            if inline_content:
                _append_line(buffers, current_section, inline_content)
            continue

        _append_line(buffers, current_section, line)

    for key in SECTION_KEYS:
        sections[key] = _finalize_lines(buffers[key])

    return sections
