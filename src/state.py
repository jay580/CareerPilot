from typing import Any, TypedDict

from .schemas import CareerAdvice, JobMatch, ResumeProfile


class JobSearchState(TypedDict, total=False):
    raw_resume_text: str
    user_preferences: dict[str, Any]
    structured_resume: ResumeProfile
    search_queries: list[str]
    raw_jobs: list[dict[str, Any]]
    search_attempts: int
    matched_jobs: list[JobMatch]
    career_advice: CareerAdvice
    selected_job_id: str | None
    cover_letter: str | None
