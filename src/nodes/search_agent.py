from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from src.state import JobSearchState
from src.schemas import SearchQueries
from src.utils.db import init_job_cache_table
from src.utils.job_fetcher import fetch_via_jobspy, fetch_via_themuse_fallback

def search_agent_node(state: JobSearchState) -> dict:
    """
    LangGraph Node 2: Generates targeted search queries from the structured resume
    and fetches deduplicated live jobs without requiring job API keys.
    """
    structured_resume = state.get("structured_resume")
    preferences = state.get("user_preferences", {})

    if not structured_resume:
        return {"error": "Cannot search jobs: structured_resume is missing."}

    # Ensure cache table exists if DATABASE_URL is configured
    init_job_cache_table()

    try:
        # 1. Generate 2-3 optimal search queries via LLM
        llm = ChatGoogleGenerativeAI(model="gemini-3.8-flash", temperature=0.1)
        query_llm = llm.with_structured_output(SearchQueries)

        prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "You are an expert technical recruiter. Based on the candidate's skills, "
                "experience level, and preferences, generate 2 to 3 concise job search queries. "
                "Keep each query 2-4 words long (e.g., 'AI ML Intern', 'Python Developer Intern'). "
                "Do NOT include city names or boolean operators like AND/OR."
            )),
            ("human", (
                "Candidate Skills: {skills}\n"
                "Experience Years: {exp_years}\n"
                "Suggested Roles: {suggested_roles}\n"
                "Target Role Preference: {target_role}"
            ))
        ])

        chain = prompt | query_llm
        query_out: SearchQueries = chain.invoke({
            "skills": ", ".join(structured_resume.get("skills", [])[:12]),
            "exp_years": structured_resume.get("total_experience_years", 0),
            "suggested_roles": ", ".join(structured_resume.get("suggested_roles", [])),
            "target_role": preferences.get("target_role", "")
        })

        queries = query_out.queries[:3]
        location = preferences.get("location", "India")

        # 2. Fetch and deduplicate jobs across queries
        seen_ids = set()
        all_jobs = []

        for q in queries:
            jobs = fetch_via_jobspy(query=q, location=location, limit=8)
            for job in jobs:
                if job["job_id"] not in seen_ids:
                    seen_ids.add(job["job_id"])
                    all_jobs.append(job)

        # 3. Trigger keyless fallback if fewer than 5 jobs were scraped
        if len(all_jobs) < 5:
            exp_years = structured_resume.get("total_experience_years", 0)
            level = "Internship" if exp_years < 1 else "Entry Level"
            fallback_jobs = fetch_via_themuse_fallback(category="Data Science", level=level)
            for job in fallback_jobs:
                if job["job_id"] not in seen_ids:
                    seen_ids.add(job["job_id"])
                    all_jobs.append(job)

        return {
            "search_queries": queries,
            "raw_jobs": all_jobs,
            "error": None
        }

    except Exception as e:
        return {"error": f"Job search failed: {str(e)}"}