from pydantic import BaseModel, Field
from typing import List, Optional


class Project(BaseModel):
    name: str = Field(description="Name of the project")
    description: str = Field(description="Brief summary of what the project does and its impact")
    tech_stack: List[str] = Field(description="Technologies, frameworks, or languages used")

class Experience(BaseModel):
    role: str = Field(description="Job title or internship role")
    company: str = Field(description="Company or organization name")
    duration: str = Field(description="Duration, e.g., 'Jun 2025 - Aug 2025' or '2 years'")
    highlights: List[str] = Field(description="Key achievements or responsibilities")

class StructuredResume(BaseModel):
    candidate_name: str = Field(description="Full name of the candidate")
    summary: str = Field(description="2-3 sentence professional summary of the candidate's profile")
    skills: List[str] = Field(description="Normalized list of technical skills, languages, frameworks, and tools")
    total_experience_years: float = Field(description="Estimated total years of work/internship experience (0.0 if fresher/student)")
    education: List[str] = Field(description="Degrees, institutions, and graduation years")
    experience: List[Experience] = Field(default_factory=list, description="Work or internship experience")
    projects: List[Project] = Field(default_factory=list, description="Notable academic or personal projects")
    suggested_roles: List[str] = Field(description="3 to 5 job titles that best fit this candidate's profile")

class SearchQueries(BaseModel):
    queries: List[str] = Field(
        description="2 to 3 short, high-signal job search queries (2-4 words each, no city names or boolean operators)."
    )