import re

_CONTROL_CHAR_PATTERN = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ufeff]")
_MULTIPLE_SPACES_PATTERN = re.compile(r"[ \t]+")
_MULTIPLE_NEWLINES_PATTERN = re.compile(r"\n{3,}")
_SEPARATOR_LINE_PATTERN = re.compile(r"^[-=_]{3,}$")
_PAGE_NUMBER_PATTERNS = [
    re.compile(r"^第\s*\d+\s*页$", re.IGNORECASE),
    re.compile(r"^第\s*\d+\s*页\s*/\s*共\s*\d+\s*页$", re.IGNORECASE),
    re.compile(r"^page\s*\d+\s*of\s*\d+$", re.IGNORECASE),
    re.compile(r"^\d+\s*/\s*\d+$", re.IGNORECASE),
]


def _is_page_number_line(line: str) -> bool:
    return any(pattern.fullmatch(line) for pattern in _PAGE_NUMBER_PATTERNS)



def clean_resume_text(raw_text: str) -> str:
    if not raw_text:
        return ""

    normalized_text = _CONTROL_CHAR_PATTERN.sub("", raw_text)
    normalized_text = normalized_text.replace("\r\n", "\n").replace("\r", "\n")

    cleaned_lines: list[str] = []
    for original_line in normalized_text.split("\n"):
        line = original_line.strip()
        line = _MULTIPLE_SPACES_PATTERN.sub(" ", line)

        if _is_page_number_line(line):
            continue

        if _SEPARATOR_LINE_PATTERN.fullmatch(line):
            continue

        cleaned_lines.append(line)

    cleaned_text = "\n".join(cleaned_lines)
    cleaned_text = _MULTIPLE_NEWLINES_PATTERN.sub("\n\n", cleaned_text)
    return cleaned_text.strip()
