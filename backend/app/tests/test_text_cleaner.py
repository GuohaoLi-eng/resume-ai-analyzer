from app.services.text_cleaner import clean_resume_text


def test_clean_resume_text_returns_empty_string_for_empty_input() -> None:
    assert clean_resume_text("") == ""


def test_clean_resume_text_removes_extra_spaces() -> None:
    raw_text = "张三   Python\t\tBackend"

    assert clean_resume_text(raw_text) == "张三 Python Backend"


def test_clean_resume_text_collapses_repeated_newlines() -> None:
    raw_text = "张三\n\n\n\n教育经历\n\n\n北京大学"

    assert clean_resume_text(raw_text) == "张三\n\n教育经历\n\n北京大学"


def test_clean_resume_text_removes_page_numbers() -> None:
    raw_text = "张三\n第 1 页 / 共 2 页\n教育经历\nPage 2 of 2\n北京大学\n1 / 2"

    assert clean_resume_text(raw_text) == "张三\n教育经历\n北京大学"


def test_clean_resume_text_removes_separator_lines() -> None:
    raw_text = "张三\n------\n教育经历\n======\n北京大学\n_____"

    assert clean_resume_text(raw_text) == "张三\n教育经历\n北京大学"


def test_clean_resume_text_preserves_paragraph_structure() -> None:
    raw_text = "张三  \r\n  电话：13800138000\r\n\r\n\r\n教育经历\r\n北京大学 本科"

    assert clean_resume_text(raw_text) == "张三\n电话：13800138000\n\n教育经历\n北京大学 本科"
