import math
import re
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any
from jobspy import scrape_jobs
from src.utils.db import get_cached_jobs, save_cached_jobs

def clean_html_text(raw_html: str) -> str:
    """Strips HTML tags and excessive whitespace from job descriptions."""
    if not raw_html:
        return ""
    soup = BeautifulSoup(raw_html, "html.parser")
    text = soup.get_text(separator="\n")
    return re.sub(r'\n{3,}', '\n\n', text).strip()

def fetch_via_jobspy(query: str, location: str = "India", limit: int = 8) -> List[Dict[str, Any]]:
    """
    Scrapes live jobs from Indeed and Naukri without API keys.
    Uses PostgreSQL cache if available.
    """
    # 1. Check Postgres cache first
    cached = get_cached_jobs(query, location)
    if cached is not None:
        print(f"[Cache Hit] Loaded {len(cached)} jobs for '{query}' ({location})")
        return cached

    # 2. Scrape live if not cached
    print(f"[Scraping] Searching Indeed & Naukri for '{query}' in '{location}'...")
    try:
        df = scrape_jobs(
            site_name=["indeed", "naukri"],
            search_term=query,
            location=location,
            results_wanted=limit,
            hours_old=168,  # Last 7 days
            country_indeed="India"
        )
    except Exception as e:
        print(f"[JobSpy Warning] Scrape failed for '{query}': {e}")
        return []

    normalized = []
    for idx, row in df.iterrows():
        desc = row.get("description")
        if desc is None or (isinstance(desc, float) and math.isnan(desc)):
            desc = ""

        clean_desc = clean_html_text(str(desc))
        if len(clean_desc) < 60:
            continue

        normalized.append({
            "job_id": f"{row.get('site', 'job')}_{row.get('id', idx)}",
            "title": str(row.get("title", "")).strip(),
            "company": str(row.get("company", "Unknown")).strip(),
            "location": str(row.get("location", location)).strip(),
            "is_remote": bool(row.get("is_remote", False)),
            "description": clean_desc,
            "apply_link": str(row.get("job_url", "")).strip(),
            "source": str(row.get("site", "JobSpy")).capitalize()
        })

    # 3. Cache results in Postgres
    if normalized:
        save_cached_jobs(query, location, normalized)

    return normalized


def fetch_via_themuse_fallback(category: str = "Data Science", level: str = "Internship") -> List[Dict[str, Any]]:
    """
    Keyless fallback API (500 req/hr free) returning full job descriptions.
    """
    url = "https://www.themuse.com/api/public/jobs"
    params = {"category": category, "level": level, "page": 1}

    try:
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        results = resp.json().get("results", [])
    except Exception as e:
        print(f"[TheMuse Warning] Fallback failed: {e}")
        return []

    normalized = []
    for item in results[:8]:
        locations = [loc.get("name") for loc in item.get("locations", [])]
        clean_desc = clean_html_text(item.get("contents", ""))
        if len(clean_desc) < 60:
            continue

        normalized.append({
            "job_id": f"muse_{item.get('id')}",
            "title": item.get("name", "").strip(),
            "company": item.get("company", {}).get("name", "Unknown").strip(),
            "location": ", ".join(locations) if locations else "Remote",
            "is_remote": any("remote" in loc.lower() for loc in locations),
            "description": clean_desc,
            "apply_link": item.get("refs", {}).get("landing_page", "").strip(),
            "source": "The Muse"
        })
    return normalized

def map_to_muse_category(skills: list[str], target_role: str) -> str:
    combined = f"{' '.join(skills)} {target_role}".lower()
    if any(k in combined for k in ["machine learning", "ai", "data", "nlp", "deep learning", "pandas"]):
        return "Data Science"
    if any(k in combined for k in ["design", "ui", "ux", "figma"]):
        return "Design & UX"
    if any(k in combined for k in ["product manager", "product management"]):
        return "Product"
    return "Software Engineering"