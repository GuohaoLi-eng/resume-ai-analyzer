from pydantic import BaseModel, Field, field_validator


class SectionSchema(BaseModel):
    basic: str = Field(default="", description="Basic resume information")
    education: str = Field(default="", description="Education section")
    work_experience: str = Field(default="", description="Work experience section")
    projects: str = Field(default="", description="Projects section")
    skills: str = Field(default="", description="Skills section")
    self_evaluation: str = Field(default="", description="Self evaluation section")
    others: str = Field(default="", description="Other unclassified content")


class ParseResultSchema(BaseModel):
    raw_text: str = Field(default="", description="Extracted raw text from the PDF")
    cleaned_text: str = Field(default="", description="Cleaned resume text")
    sections: SectionSchema = Field(default_factory=SectionSchema, description="Segmented resume sections")
    page_count: int = Field(default=0, ge=0, description="Total number of PDF pages")
    text_length: int = Field(default=0, ge=0, description="Length of extracted text")
    cleaned_text_length: int = Field(default=0, ge=0, description="Length of cleaned text")
    parser: str = Field(default="", description="PDF parser name")


class EducationItemSchema(BaseModel):
    school: str = Field(default="", description="School name")
    degree: str = Field(default="", description="Degree name")
    major: str = Field(default="", description="Major name")
    start_date: str = Field(default="", description="Education start date")
    end_date: str = Field(default="", description="Education end date")


class ProjectItemSchema(BaseModel):
    name: str = Field(default="", description="Project name")
    description: str = Field(default="", description="Project description")
    technologies: list[str] = Field(default_factory=list, description="Project technologies")
    responsibilities: str = Field(default="", description="Project responsibilities")


class KeyInfoSchema(BaseModel):
    name: str = Field(default="", description="Candidate name")
    phone: str = Field(default="", description="Phone number")
    email: str = Field(default="", description="Email address")
    address: str = Field(default="", description="Address or current location")
    job_intention: str = Field(default="", description="Job intention")
    expected_salary: str = Field(default="", description="Expected salary")
    years_of_experience: str = Field(default="", description="Years of experience")
    education: list[EducationItemSchema] = Field(default_factory=list, description="Education background")
    projects: list[ProjectItemSchema] = Field(default_factory=list, description="Project experiences")
    skills: list[str] = Field(default_factory=list, description="Skill keywords")


class UploadResponseSchema(BaseModel):
    resume_id: str = Field(..., description="Unique identifier of uploaded resume")
    filename: str = Field(..., description="Original uploaded filename")
    file_sha256: str = Field(..., description="SHA256 hash of uploaded file")
    parse_result: ParseResultSchema = Field(default_factory=ParseResultSchema, description="Structured PDF parse result")
    key_info: KeyInfoSchema = Field(default_factory=KeyInfoSchema, description="Extracted key information")
    cache_hit: bool = Field(..., description="Whether resume parse result was served from cache")
    message: str = Field(..., description="Upload result message")


class MatchRequestSchema(BaseModel):
    job_description: str = Field(..., min_length=1, description="Target job description")

    @field_validator("job_description")
    @classmethod
    def validate_job_description(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("job_description must not be empty")
        return value


class JobAnalysisSchema(BaseModel):
    required_skills: list[str] = Field(default_factory=list, description="Required skills extracted from job description")
    preferred_skills: list[str] = Field(default_factory=list, description="Preferred skills extracted from job description")
    education_requirement: str = Field(default="", description="Education requirement extracted from job description")
    experience_requirement: str = Field(default="", description="Experience requirement extracted from job description")
    responsibilities: list[str] = Field(default_factory=list, description="Responsibilities extracted from job description")
    domain_keywords: list[str] = Field(default_factory=list, description="Domain keywords extracted from job description")


class ScoreSchema(BaseModel):
    total: int = Field(default=0, ge=0, le=100, description="Overall match score")
    skill_match: int = Field(default=0, ge=0, le=100, description="Skill match score")
    experience_relevance: int = Field(default=0, ge=0, le=100, description="Experience relevance score")
    education_fit: int = Field(default=0, ge=0, le=100, description="Education fit score")
    project_relevance: int = Field(default=0, ge=0, le=100, description="Project relevance score")
    ai_score: int = Field(default=0, ge=0, le=100, description="AI-assisted score")


class MatchResultSchema(BaseModel):
    matched_keywords: list[str] = Field(default_factory=list, description="Matched keywords between resume and JD")
    missing_keywords: list[str] = Field(default_factory=list, description="Missing keywords from resume")
    score: ScoreSchema = Field(default_factory=ScoreSchema, description="Structured score breakdown")
    reason: str = Field(default="", description="Match reason")
    suggestions: list[str] = Field(default_factory=list, description="Optimization or interview suggestions")


class MatchResponseSchema(BaseModel):
    resume_id: str = Field(..., description="Unique identifier of the resume")
    job_description: str = Field(..., description="Original target job description")
    job_analysis: JobAnalysisSchema = Field(default_factory=JobAnalysisSchema, description="Structured job analysis payload")
    match_result: MatchResultSchema = Field(default_factory=MatchResultSchema, description="Structured resume-job matching result payload")
    cache_hit: bool = Field(..., description="Whether resume-job match result was served from cache")


class ResumeDetailResponseSchema(BaseModel):
    resume_id: str = Field(..., description="Unique identifier of the resume")
    parse_result: ParseResultSchema = Field(default_factory=ParseResultSchema, description="Current parse result payload")
    key_info: KeyInfoSchema = Field(default_factory=KeyInfoSchema, description="Extracted key information")


class ResumeSummaryResponseSchema(BaseModel):
    resume_id: str = Field(..., description="Unique identifier of the resume")
    name: str = Field(default="", description="Candidate name")
    phone: str = Field(default="", description="Phone number")
    email: str = Field(default="", description="Email address")
    skills: list[str] = Field(default_factory=list, description="Skill keywords")
    education: list[EducationItemSchema] = Field(default_factory=list, description="Education background")
    project_count: int = Field(default=0, ge=0, description="Project count")
    cache_hit: bool = Field(default=False, description="Whether summary data came from cache")


ResumeSections = SectionSchema
EducationItem = EducationItemSchema
ProjectItem = ProjectItemSchema
ResumeKeyInfo = KeyInfoSchema
ResumeParseResult = ParseResultSchema
ResumeUploadResponse = UploadResponseSchema
ResumeParseResultResponse = ResumeDetailResponseSchema
ResumeMatchRequest = MatchRequestSchema
JobAnalysis = JobAnalysisSchema
Score = ScoreSchema
ResumeMatchResponse = MatchResponseSchema
