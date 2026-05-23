import re
from utils.gemini_client import generate_json
from utils.whois_check import check_domain
from utils.hunter_check import extract_email, verify_email
from utils.serp_check import check_glassdoor, extract_company_name

_VERIFY_PROMPT = """
You are a job verification expert. Analyze this job posting for legitimacy, quality, and fairness.
Respond with ONLY valid JSON — no markdown, no backticks, no extra text.

Job Posting:
{job_text}

External verification data collected before this analysis:
- WHOIS domain check: {whois_summary}
- Hunter.io email check: {hunter_summary}
- Glassdoor company check: {glassdoor_summary}

Use the external data above as hard evidence when scoring. These are real API results, not guesses.

Score each signal from 0 to 100 using this logic:

REAL (0-100): Is this a genuine job from a real company?
  90-100: Named company, verified business email, professional domain, specific team/manager mentioned
  60-89:  Company name present, email unverified but plausible, reasonable description
  30-59:  Vague company, free email (gmail/yahoo), unrealistic claims
  0-29:   No company name, asks for personal/banking info, fake domain, payment required to apply
  IMPORTANT: If Hunter.io flagged the email as disposable or webmail — cap real_score at 35.
  IMPORTANT: If WHOIS domain is under 90 days old — cap real_score at 40.

ACTIVE (0-100): Is anyone actively monitoring this posting?
  90-100: Posted recently, named recruiter, specific interview process described
  60-89:  Posted within 30 days, general application instructions
  30-59:  No date, generic language, likely automated repost
  0-29:   "Urgently hiring" without specifics, no contact, classic ghost job signals

FAIR (0-100): Is the compensation and workload reasonable?
  90-100: Clear salary range matching market rate, defined scope, standard contract terms
  60-89:  Salary mentioned but vague, reasonable scope
  30-59:  No salary, overloaded requirements for junior pay, unpaid trial mentioned
  0-29:   Commission-only, earn $X/hour without specifics, required upfront payment, exploitative scope

CREDIBLE (0-100): Does the company have legitimate standing?
  90-100: Glassdoor rating 4.0+ with many reviews, known brand, verifiable company details
  60-89:  Found on Glassdoor with moderate rating, some company details present
  30-59:  No Glassdoor presence, generic company description
  0-29:   No verifiable company info, contradictory details, scam characteristics
  IMPORTANT: If Glassdoor rating exists, use it directly in credible_reason with the exact number.
  IMPORTANT: If no Glassdoor presence — note this as a credibility concern.

Return this EXACT JSON structure with no additional fields:
{{
  "real_score": <integer 0-100>,
  "real_reason": "cite specific evidence — include email verification result and domain age",
  "active_score": <integer 0-100>,
  "active_reason": "cite specific text or evidence from the posting",
  "fair_score": <integer 0-100>,
  "fair_reason": "cite specific text or evidence from the posting",
  "credible_score": <integer 0-100>,
  "credible_reason": "cite Glassdoor rating if available, otherwise explain why credibility is uncertain",
  "overall_score": <integer 0-100, average of all 4>,
  "verdict": "one sentence final verdict citing specific evidence including API results",
  "red_flags": [
    "exact quote or specific finding — explain why it is suspicious",
    "second red flag with evidence",
    "third red flag with evidence"
  ],
  "green_flags": [
    "positive signal with evidence",
    "second positive signal",
    "third positive signal"
  ],
  "next_steps": [
    "specific actionable step for the applicant",
    "second step",
    "third step"
  ],
  "highlighted_text": [
    {{"text": "exact phrase from the posting", "type": "red", "reason": "why this is a red flag"}},
    {{"text": "exact phrase from the posting", "type": "green", "reason": "why this is positive"}}
  ]
}}

Rules:
- Never say 'seems suspicious' without quoting exact text from the posting
- highlighted_text must use verbatim phrases from the posting
- Include at least 2 highlighted_text entries
- overall_score = round((real_score + active_score + fair_score + credible_score) / 4)
"""


def _extract_domain_from_text(text: str) -> str | None:
    email_match = re.search(r"[a-zA-Z0-9._%+-]+@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", text)
    if email_match:
        return email_match.group(1)
    url_match = re.search(
        r"(?:https?://)?(?:www\.)?([a-zA-Z0-9-]+\.[a-zA-Z]{2,})(?:/[^\s]*)?", text
    )
    if url_match:
        domain = url_match.group(1)
        skip = {"linkedin.com", "indeed.com", "glassdoor.com", "ziprecruiter.com", "google.com"}
        if domain.lower() not in skip:
            return domain
    return None


def verify_job(job_text: str) -> dict:
    """Run 4-signal verification on a job posting using WHOIS + Hunter.io + SerpAPI + Gemini."""

    # ── Collect external evidence ────────────────────────────────────────────
    domain = _extract_domain_from_text(job_text)
    whois_data = check_domain(domain) if domain else {}
    whois_summary = (
        f"Domain: {whois_data.get('domain')} | "
        f"Age: {whois_data.get('age_years', 'unknown')} years | "
        f"Exists: {whois_data.get('exists')} | "
        f"Trust score: {whois_data.get('score', 'N/A')} | "
        f"{whois_data.get('reason', '')}"
        if whois_data
        else "No domain found in posting"
    )

    email = extract_email(job_text)
    hunter_data = verify_email(email) if email else {"summary": "No email address found in posting", "checked": False}
    hunter_summary = hunter_data.get("summary", "Not checked")

    company = extract_company_name(job_text)
    glassdoor_data = check_glassdoor(company) if company else {"summary": "Could not extract company name", "checked": False}
    glassdoor_summary = glassdoor_data.get("summary", "Not checked")

    # ── Ask Gemini with all real evidence ────────────────────────────────────
    prompt = _VERIFY_PROMPT.format(
        job_text=job_text[:4000],
        whois_summary=whois_summary,
        hunter_summary=hunter_summary,
        glassdoor_summary=glassdoor_summary,
    )
    result = generate_json(prompt)

    # ── Hard overrides based on verified API data ────────────────────────────
    # WHOIS: new domain caps real_score
    if whois_data and whois_data.get("score", 100) < 30:
        result["real_score"] = min(result.get("real_score", 50), 35)
        result["real_reason"] = f"{result.get('real_reason', '')} | WHOIS: {whois_data['reason']}"
        _add_flag(result, "red_flags", f"Domain alert: {whois_data['reason']}")

    # Hunter.io: disposable/webmail/invalid email caps real_score
    if hunter_data.get("checked"):
        if hunter_data.get("is_disposable"):
            result["real_score"] = min(result.get("real_score", 50), 20)
            _add_flag(result, "red_flags", f"Email alert: {hunter_summary}")
        elif hunter_data.get("is_webmail"):
            result["real_score"] = min(result.get("real_score", 50), 35)
            _add_flag(result, "red_flags", f"Email alert: {hunter_summary}")
        elif hunter_data.get("is_valid"):
            _add_flag(result, "green_flags", f"Email verified: {hunter_summary}")

    # SerpAPI: Glassdoor rating adjusts credible_score
    if glassdoor_data.get("checked"):
        rating = glassdoor_data.get("rating")
        if rating is not None:
            if rating >= 4.0:
                result["credible_score"] = max(result.get("credible_score", 0), 75)
                _add_flag(result, "green_flags", f"Glassdoor: {glassdoor_summary}")
            elif rating >= 3.0:
                result["credible_score"] = max(result.get("credible_score", 0), 55)
            else:
                result["credible_score"] = min(result.get("credible_score", 100), 40)
                _add_flag(result, "red_flags", f"Glassdoor: {glassdoor_summary}")
        elif not glassdoor_data.get("found"):
            result["credible_score"] = min(result.get("credible_score", 100), 45)
            _add_flag(result, "red_flags", f"No Glassdoor presence: {glassdoor_summary}")

    # ── Recompute overall score ──────────────────────────────────────────────
    result["overall_score"] = round(
        (
            result.get("real_score", 0)
            + result.get("active_score", 0)
            + result.get("fair_score", 0)
            + result.get("credible_score", 0)
        )
        / 4
    )

    # ── Attach raw evidence for transparency ────────────────────────────────
    result["evidence"] = {
        "whois": whois_data,
        "hunter": hunter_data,
        "glassdoor": glassdoor_data,
    }
    result["ai_assisted"] = True
    return result


def _add_flag(result: dict, key: str, message: str) -> None:
    """Add a flag message if it is not already present."""
    flags = result.setdefault(key, [])
    if message not in flags:
        flags.insert(0, message)
