from typing import TypedDict, List, Optional, Dict, Any

class JobSearchState(TypedDict):
    # Inputs
    pdf_path: str
    user_preferences: Dict[str, Any]      # e.g., {"target_role": "AI Engineer", "location": "Remote"}
    
    # Part 1: Resume Parser Outputs
    raw_resume_text: str
    structured_resume: Optional[Dict[str, Any]]
    
    # Part 2: Search & Matching Outputs (To be built next)
    search_queries: List[str]
    raw_jobs: List[Dict[str, Any]]
    matched_jobs: List[Dict[str, Any]]
    
    # Part 3: Advisor & Cover Letter Outputs
    career_advice: Optional[Dict[str, Any]]
    selected_job_id: Optional[str]
    cover_letter: Optional[str]
    
    # Error handling
    error: Optional[str]