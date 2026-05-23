import os
import re
import requests


def check_glassdoor(company_name: str) -> dict:
    """Search Glassdoor rating for a company via SerpAPI."""
    result = {
        "company": company_name,
        "checked": False,
        "rating": None,
        "review_count": None,
        "found": False,
        "summary": "Glassdoor not checked",
    }

    api_key = os.getenv("SERPAPI_KEY")
    if not api_key or not company_name:
        result["summary"] = "SerpAPI key not configured — Glassdoor not checked"
        return result

    try:
        resp = requests.get(
            "https://serpapi.com/search",
            params={
                "engine": "google",
                "q": f"{company_name} glassdoor reviews rating",
                "api_key": api_key,
                "num": 5,
            },
            timeout=10,
        )
        data = resp.json()
        organic = data.get("organic_results", [])

        for item in organic:
            link = item.get("link", "").lower()
            snippet = item.get("snippet", "")

            if "glassdoor.com" in link:
                result["found"] = True
                result["checked"] = True

                rating_match = re.search(
                    r"(\d+\.?\d*)\s*(?:out of 5|\/5|stars?)", snippet, re.IGNORECASE
                )
                if rating_match:
                    result["rating"] = float(rating_match.group(1))

                review_match = re.search(r"([\d,]+)\s*reviews?", snippet, re.IGNORECASE)
                if review_match:
                    result["review_count"] = int(review_match.group(1).replace(",", ""))

                if result["rating"] is not None:
                    result["summary"] = (
                        f"Glassdoor: {result['rating']}/5"
                        + (f" from {result['review_count']:,} reviews" if result["review_count"] else "")
                    )
                else:
                    result["summary"] = "Found on Glassdoor but rating not parsed from snippet"
                break

        if not result["found"]:
            result["checked"] = True
            result["summary"] = f"'{company_name}' has no Glassdoor presence — unverifiable employer reputation"

    except Exception as e:
        result["summary"] = f"SerpAPI check failed: {str(e)[:60]}"

    return result


def extract_company_name(job_text: str) -> str | None:
    """Try to pull the company name from a job posting."""
    patterns = [
        r"(?:company|employer|about us|we are|at)\s*[:\-]?\s*([A-Z][A-Za-z0-9\s&.,'-]{2,40})",
        r"([A-Z][A-Za-z0-9\s&]+(?:Inc|Ltd|Corp|LLC|Technologies|Solutions|Digital|Labs|AI|Tech)?)\s+is\s+(?:hiring|seeking|looking)",
    ]
    for pattern in patterns:
        match = re.search(pattern, job_text)
        if match:
            name = match.group(1).strip().rstrip(".,")
            if 2 < len(name) < 50:
                return name
    return None
