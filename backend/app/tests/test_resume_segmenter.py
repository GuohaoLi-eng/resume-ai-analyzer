from app.services.resume_segmenter import segment_resume_text


def test_segment_resume_text_recognizes_basic_content_before_first_heading() -> None:
    cleaned_text = "张三\n电话：13800138000\n邮箱：test@example.com"

    result = segment_resume_text(cleaned_text)

    assert result["basic"] == "张三\n电话：13800138000\n邮箱：test@example.com"


def test_segment_resume_text_recognizes_education_section() -> None:
    cleaned_text = "教育经历\n北京大学 本科 计算机科学"

    result = segment_resume_text(cleaned_text)

    assert result["education"] == "北京大学 本科 计算机科学"


def test_segment_resume_text_recognizes_work_experience_section() -> None:
    cleaned_text = "工作经历：\n某科技公司 Python 后端开发工程师"

    result = segment_resume_text(cleaned_text)

    assert result["work_experience"] == "某科技公司 Python 后端开发工程师"


def test_segment_resume_text_recognizes_projects_section() -> None:
    cleaned_text = "项目经历:\n智能简历分析系统\n负责 PDF 解析和规则分段"

    result = segment_resume_text(cleaned_text)

    assert result["projects"] == "智能简历分析系统\n负责 PDF 解析和规则分段"


def test_segment_resume_text_recognizes_skills_section() -> None:
    cleaned_text = "专业技能\nPython FastAPI Redis MySQL"

    result = segment_resume_text(cleaned_text)

    assert result["skills"] == "Python FastAPI Redis MySQL"


def test_segment_resume_text_recognizes_self_evaluation_section() -> None:
    cleaned_text = "自我评价\n学习能力强，责任心强"

    result = segment_resume_text(cleaned_text)

    assert result["self_evaluation"] == "学习能力强，责任心强"


def test_segment_resume_text_routes_unknown_heading_to_others() -> None:
    cleaned_text = "张三\n荣誉奖项\n校级一等奖学金"

    result = segment_resume_text(cleaned_text)

    assert result["basic"] == "张三"
    assert result["others"] == "校级一等奖学金"


def test_segment_resume_text_handles_missing_sections_without_error() -> None:
    cleaned_text = "张三\n教育背景\n北京大学"

    result = segment_resume_text(cleaned_text)

    assert result["basic"] == "张三"
    assert result["education"] == "北京大学"
    assert result["work_experience"] == ""
    assert result["projects"] == ""
    assert result["skills"] == ""
    assert result["self_evaluation"] == ""
    assert result["others"] == ""
