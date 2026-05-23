import re
import whois
from datetime import datetime, timezone


def _extract_domain(url: str) -> str:
    """Strip protocol, www, and path — return bare domain."""
    url = url.strip().lower()
    url = re.sub(r"^https?://", "", url)
    url = re.sub(r"^www\.", "", url)
    url = url.split("/")[0].split("?")[0]
    return url


def _score_from_age(age_days: int) -> tuple[int, str]:
    if age_days <= 30:
        return 5, f"Domain is only {age_days} days old — very new, high risk"
    if age_days <= 180:
        return 30, f"Domain is {age_days} days old — relatively new, proceed with caution"
    if age_days <= 365:
        return 60, f"Domain is {age_days} days old — moderate age"
    if age_days <= 1095:
        return 80, f"Domain is {age_days // 365} year(s) old — established"
    return 95, f"Domain is {age_days // 365} year(s) old — well-established, trusted"


def check_domain(domain: str) -> dict:
    """Return domain age, registration info, and trust score."""
    domain = _extract_domain(domain)
    result = {
        "domain": domain,
        "exists": False,
        "age_days": None,
        "age_years": None,
        "created": None,
        "registrar": None,
        "score": 0,
        "reason": "Domain could not be verified",
    }
    try:
        info = whois.whois(domain)
        created = info.creation_date
        if isinstance(created, list):
            created = created[0]
        if created is None:
            result["reason"] = "No creation date found in WHOIS record"
            return result
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        age_days = (datetime.now(timezone.utc) - created).days
        score, reason = _score_from_age(age_days)
        result.update(
            {
                "exists": True,
                "age_days": age_days,
                "age_years": round(age_days / 365, 1),
                "created": created.strftime("%Y-%m-%d"),
                "registrar": info.registrar,
                "score": score,
                "reason": reason,
            }
        )
    except Exception as e:
        result["reason"] = f"WHOIS lookup failed: {str(e)[:80]}"
    return result
