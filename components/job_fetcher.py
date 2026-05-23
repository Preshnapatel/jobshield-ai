import os
import json
import requests
from pathlib import Path

_BACKUP_PATH = Path(__file__).parent.parent / "data" / "backup_jobs.json"


def _load_backup() -> list[dict]:
    with open(_BACKUP_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def fetch_jobs(query: str, location: str = "remote") -> list[dict]:
    """Fetch remote jobs via JSearch API. Falls back silently to backup_jobs.json."""
    api_key = os.getenv("JSEARCH_API_KEY")
    if api_key:
        try:
            resp = requests.get(
                "https://jsearch.p.rapidapi.com/search",
                headers={
                    "X-RapidAPI-Key": api_key,
                    "X-RapidAPI-Host": "jsearch.p.rapidapi.com",
                },
                params={
                    "query": f"{query} {location}",
                    "num_pages": "1",
                    "date_posted": "month",
                    "remote_jobs_only": "true",
                },
                timeout=12,
            )
            data = resp.json()
            jobs = data.get("data", [])
            if jobs:
                return [_normalize_jsearch(j) for j in jobs[:10]]
        except Exception:
            pass

    return _load_backup()


def _normalize_jsearch(job: dict) -> dict:
    """Normalise a JSearch API result to our standard shape."""
    sal_min = job.get("job_min_salary") or 0
    sal_max = job.get("job_max_salary") or 0
    salary = (
        f"${sal_min:,.0f}–${sal_max:,.0f} {job.get('job_salary_currency','CAD')}/yr"
        if sal_min or sal_max
        else "Not specified"
    )
    return {
        "id": job.get("job_id", ""),
        "title": job.get("job_title", ""),
        "company": job.get("employer_name", ""),
        "location": "Remote" if job.get("job_is_remote") else job.get("job_city", ""),
        "salary_range": salary,
        "description": (job.get("job_description") or "")[:1500],
        "email": "",
        "posted_days_ago": None,
        "vera_score": None,
        "company_domain": job.get("employer_website", ""),
        "apply_link": job.get("job_apply_link", ""),
    }
