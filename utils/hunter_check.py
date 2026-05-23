import os
import re
import requests


def extract_email(text: str) -> str | None:
    """Pull the first email address out of a job posting."""
    match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    return match.group(0) if match else None


def verify_email(email: str) -> dict:
    """Verify a recruiter email via Hunter.io. Returns score and flags."""
    result = {
        "email": email,
        "checked": False,
        "is_valid": None,
        "score": None,
        "is_disposable": None,
        "is_webmail": None,
        "summary": "Email not checked",
    }

    api_key = os.getenv("HUNTER_API_KEY")
    if not api_key or not email:
        result["summary"] = "Hunter.io key not configured — email not verified"
        return result

    try:
        resp = requests.get(
            "https://api.hunter.io/v2/email-verifier",
            params={"email": email, "api_key": api_key},
            timeout=8,
        )
        data = resp.json().get("data", {})
        hunter_result = data.get("result", "unknown")
        score = data.get("score", 0)
        disposable = data.get("disposable", False)
        webmail = data.get("webmail", False)

        is_valid = hunter_result in ("deliverable", "risky")

        if disposable:
            summary = f"Disposable/temporary email address — major red flag"
        elif webmail:
            summary = f"Personal webmail account ({email.split('@')[1]}) — not a business domain"
        elif not is_valid:
            summary = f"Email '{email}' could not be verified as deliverable (score: {score}/100)"
        else:
            summary = f"Email '{email}' verified as a real business address (score: {score}/100)"

        result.update(
            {
                "checked": True,
                "is_valid": is_valid,
                "score": score,
                "is_disposable": disposable,
                "is_webmail": webmail,
                "summary": summary,
            }
        )
    except Exception as e:
        result["summary"] = f"Hunter.io check failed: {str(e)[:60]}"

    return result
