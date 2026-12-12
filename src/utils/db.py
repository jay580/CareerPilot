import os
import json
import psycopg
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional

def get_db_connection():
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise RuntimeError("DATABASE_URL environment variable is not set")
    return psycopg.connect(db_url)

def init_job_cache_table():
    """Creates the job_cache table if it does not exist."""
    conn = get_db_connection()
    if not conn:
        return
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS job_cache (
                        cache_key TEXT PRIMARY KEY,
                        jobs_json JSONB NOT NULL,
                        cached_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    );
                """)
    finally:
        conn.close()

def get_cached_jobs(query: str, location: str, max_age_hours: int = 24) -> Optional[List[Dict[str, Any]]]:
    """Returns cached jobs if fetched within max_age_hours, else None."""
    conn = get_db_connection()
    if not conn:
        return None

    cache_key = f"{query.strip().lower()}::{location.strip().lower()}"
    cutoff = datetime.now(timezone.utc) - timedelta(hours=max_age_hours)

    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT jobs_json FROM job_cache WHERE cache_key = %s AND cached_at >= %s;",
                    (cache_key, cutoff)
                )
                row = cur.fetchone()
                return row[0] if row else None
    finally:
        conn.close()

def save_cached_jobs(query: str, location: str, jobs: List[Dict[str, Any]]):
    """Upserts scraped job results into PostgreSQL."""
    conn = get_db_connection()
    if not conn or not jobs:
        return

    cache_key = f"{query.strip().lower()}::{location.strip().lower()}"
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO job_cache (cache_key, jobs_json, cached_at)
                    VALUES (%s, %s::jsonb, NOW())
                    ON CONFLICT (cache_key)
                    DO UPDATE SET jobs_json = EXCLUDED.jobs_json, cached_at = NOW();
                """, (cache_key, json.dumps(jobs)))
    finally:
        conn.close()