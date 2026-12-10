from pydantic import BaseModel, Field


class ResumeProfile(BaseModel):
    skills: list[str] = Field(default_factory=list)
    experience_years: float | None = None
    projects: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    preferred_roles: list[str] = Field(default_factory=list)


class JobMatch(BaseModel):
    job_id: str
    match_score: float = Field(ge=0, le=100)
    matching_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)


class CareerAdvice(BaseModel):
    resume_bullet_rewrites: list[str] = Field(default_factory=list)
    ats_keyword_gaps: list[str] = Field(default_factory=list)
    recommended_skills_or_projects: list[str] = Field(default_factory=list)
