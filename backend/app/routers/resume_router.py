import logging

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.schemas.resume_schema import JobAnalysisSchema
from app.schemas.resume_schema import KeyInfoSchema
from app.schemas.resume_schema import MatchRequestSchema
from app.schemas.resume_schema import MatchResponseSchema
from app.schemas.resume_schema import MatchResultSchema
from app.schemas.resume_schema import ParseResultSchema
from app.schemas.resume_schema import ResumeDetailResponseSchema
from app.schemas.resume_schema import ResumeSummaryResponseSchema
from app.schemas.resume_schema import UploadResponseSchema
from app.services.cache_service import build_resume_match_cache_key
from app.services.cache_service import build_resume_parse_cache_key
from app.services.cache_service import get_cache
from app.services.cache_service import set_cache
from app.services.info_extractor import extract_key_info
from app.services.info_extractor import empty_key_info
from app.services.job_analyzer import analyze_job_description
from app.services.matcher import calculate_match_score
from app.services.pdf_parser import PDFParseError
from app.services.pdf_parser import parse_pdf
from app.services.resume_segmenter import segment_resume_text
from app.services.text_cleaner import clean_resume_text
from app.utils.file_utils import calculate_sha256

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/resumes", tags=["resumes"])
RESUME_STORE: dict[str, dict] = {}

_MOCK_RESUME_INFO = {
    "skills": ["Python", "FastAPI", "Redis", "MySQL"],
    "years_of_experience": "3年",
    "education": [{"degree": "本科"}],
    "projects": [
        {
            "name": "Mock Project",
            "description": "使用 Python FastAPI Redis MySQL 进行后端接口开发和系统性能优化",
            "technologies": ["Python", "FastAPI", "Redis", "MySQL"],
            "responsibilities": "后端接口开发",
        }
    ],
}


def _get_resume_data_or_404(resume_id: str) -> dict:
    if not resume_id.strip():
        raise HTTPException(status_code=400, detail="resume_id cannot be empty")

    resume_data = RESUME_STORE.get(resume_id)
    if resume_data is None:
        raise HTTPException(status_code=404, detail="Resume not found")
    return resume_data


def _safe_get_cache(key: str):
    try:
        return get_cache(key)
    except Exception as exc:  # pragma: no cover
        logger.warning("Failed to read cache key %s: %s", key, exc)
        return None


def _safe_set_cache(key: str, payload: dict) -> None:
    try:
        set_cache(key, payload)
    except Exception as exc:  # pragma: no cover
        logger.warning("Failed to write cache key %s: %s", key, exc)


@router.post(
    "/upload",
    response_model=UploadResponseSchema,
    summary="Upload and parse resume PDF",
    description="Upload a PDF resume, parse text, clean content, segment sections, extract key info, and cache the result.",
    status_code=200,
)
async def upload_resume(file: UploadFile | None = File(default=None, description="Resume PDF file")) -> UploadResponseSchema:
    if file is None:
        raise HTTPException(status_code=400, detail="No file was uploaded")

    if not file.filename:
        raise HTTPException(status_code=400, detail="Uploaded file must have a filename")

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    if file.content_type and file.content_type.lower() != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    file_sha256 = calculate_sha256(file_bytes)
    resume_id = file_sha256[:16]
    cache_key = build_resume_parse_cache_key(file_sha256)
    cached_payload = _safe_get_cache(cache_key)

    if cached_payload is not None:
        parse_result = ParseResultSchema(**cached_payload.get("parse_result", {}))
        key_info = KeyInfoSchema(**cached_payload.get("key_info", {}))
        cached_resume_id = str(cached_payload.get("resume_id") or resume_id)

        RESUME_STORE[cached_resume_id] = {
            "parse_result": parse_result.model_dump(),
            "key_info": key_info.model_dump(),
            "file_sha256": file_sha256,
        }

        return UploadResponseSchema(
            resume_id=cached_resume_id,
            filename=file.filename,
            file_sha256=file_sha256,
            parse_result=parse_result,
            key_info=key_info,
            message="resume parsed successfully",
            cache_hit=True,
        )

    try:
        parse_result = parse_pdf(file_bytes=file_bytes, filename=file.filename)
    except PDFParseError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    cleaned_text = clean_resume_text(parse_result["raw_text"])
    sections = segment_resume_text(cleaned_text)
    key_info = extract_key_info(cleaned_text=cleaned_text, sections=sections)

    parse_result["cleaned_text"] = cleaned_text
    parse_result["sections"] = sections
    parse_result["cleaned_text_length"] = len(cleaned_text)

    parse_result_schema = ParseResultSchema(**parse_result)
    key_info_schema = KeyInfoSchema(**key_info)

    cache_payload = {
        "resume_id": resume_id,
        "file_sha256": file_sha256,
        "parse_result": parse_result_schema.model_dump(),
        "key_info": key_info_schema.model_dump(),
    }
    _safe_set_cache(cache_key, cache_payload)

    RESUME_STORE[resume_id] = {
        "parse_result": parse_result_schema.model_dump(),
        "key_info": key_info_schema.model_dump(),
        "file_sha256": file_sha256,
    }

    return UploadResponseSchema(
        resume_id=resume_id,
        filename=file.filename,
        file_sha256=file_sha256,
        parse_result=parse_result_schema,
        key_info=key_info_schema,
        message="resume parsed successfully",
        cache_hit=False,
    )


@router.get(
    "/{resume_id}",
    response_model=ResumeDetailResponseSchema,
    summary="Get parsed resume detail",
    description="Retrieve parsed resume content and extracted key information by resume_id.",
    status_code=200,
)
async def get_resume_parse_result(resume_id: str) -> ResumeDetailResponseSchema:
    resume_data = _get_resume_data_or_404(resume_id)
    return ResumeDetailResponseSchema(
        resume_id=resume_id,
        parse_result=ParseResultSchema(**resume_data.get("parse_result", {})),
        key_info=KeyInfoSchema(**resume_data.get("key_info", {})),
    )


@router.get(
    "/{resume_id}/summary",
    response_model=ResumeSummaryResponseSchema,
    summary="Get resume summary",
    description="Retrieve lightweight resume summary data for frontend list or preview display.",
    status_code=200,
)
async def get_resume_summary(resume_id: str) -> ResumeSummaryResponseSchema:
    resume_data = _get_resume_data_or_404(resume_id)
    key_info = KeyInfoSchema(**resume_data.get("key_info", {}))
    return ResumeSummaryResponseSchema(
        resume_id=resume_id,
        name=key_info.name,
        phone=key_info.phone,
        email=key_info.email,
        skills=key_info.skills,
        education=key_info.education,
        project_count=len(key_info.projects),
        cache_hit=False,
    )


@router.post(
    "/{resume_id}/match",
    response_model=MatchResponseSchema,
    summary="Match resume with job description",
    description="Analyze the job description and calculate resume-job matching scores for a stored resume.",
    status_code=200,
)
async def match_resume(resume_id: str, payload: MatchRequestSchema) -> MatchResponseSchema:
    if not resume_id.strip():
        raise HTTPException(status_code=400, detail="resume_id cannot be empty")

    if resume_id == "mock_resume_id":
        resume_info = _MOCK_RESUME_INFO
    else:
        resume_data = _get_resume_data_or_404(resume_id)
        resume_info = resume_data.get("key_info", empty_key_info())

    cache_key = build_resume_match_cache_key(resume_id, payload.job_description)
    cached_payload = _safe_get_cache(cache_key)
    if cached_payload is not None:
        return MatchResponseSchema(
            resume_id=resume_id,
            job_description=payload.job_description,
            job_analysis=JobAnalysisSchema(**cached_payload.get("job_analysis", {})),
            match_result=MatchResultSchema(**cached_payload.get("match_result", {})),
            cache_hit=True,
        )

    job_analysis = analyze_job_description(payload.job_description)
    match_result = calculate_match_score(resume_info, job_analysis)

    _safe_set_cache(
        cache_key,
        {
            "resume_id": resume_id,
            "job_description": payload.job_description,
            "job_analysis": JobAnalysisSchema(**job_analysis).model_dump(),
            "match_result": MatchResultSchema(**match_result).model_dump(),
        },
    )

    return MatchResponseSchema(
        resume_id=resume_id,
        job_description=payload.job_description,
        job_analysis=JobAnalysisSchema(**job_analysis),
        match_result=MatchResultSchema(**match_result),
        cache_hit=False,
    )
