from utils.gemini_client import generate_json

_MARKETS = {
    "Canada": {"currency": "CAD", "currency_symbol": "C$", "permit_note": True},
    "USA": {"currency": "USD", "currency_symbol": "$", "permit_note": True},
    "UK": {"currency": "GBP", "currency_symbol": "£", "permit_note": True},
    "Australia": {"currency": "AUD", "currency_symbol": "A$", "permit_note": True},
    "Germany": {"currency": "EUR", "currency_symbol": "€", "permit_note": True},
    "Netherlands": {"currency": "EUR", "currency_symbol": "€", "permit_note": True},
    "Singapore": {"currency": "SGD", "currency_symbol": "S$", "permit_note": True},
    "UAE": {"currency": "AED", "currency_symbol": "AED", "permit_note": True},
    "Remote Global": {"currency": "USD", "currency_symbol": "$", "permit_note": False},
}

SUPPORTED_MARKETS = list(_MARKETS.keys())

_TRANSLATE_PROMPT = """
You are an expert in international job markets and global credential recognition.
Respond with ONLY valid JSON — no markdown, no backticks, no extra text.

Translate this professional profile for the target job market.

Job Title: {job_title}
Country of Origin / Previous Market: {previous_country}
Target Role Type: {target_role}
Target Market: {target_market}
Local Currency: {currency} ({currency_symbol})

Return this EXACT JSON structure:
{{
  "local_title": "the exact job title recruiters in {target_market} search for — not a translation, the actual local term",
  "keywords": [
    "keyword1", "keyword2", "keyword3", "keyword4", "keyword5",
    "keyword6", "keyword7", "keyword8"
  ],
  "salary_min": <integer, annual {currency}, no symbols — realistic for this market in 2025>,
  "salary_max": <integer, annual {currency}, no symbols — realistic for this market in 2025>,
  "salary_currency": "{currency}",
  "summary": "2-sentence summary of how this profile positions in the {target_market} market",
  "cultural_tip": "one specific, actionable cultural tip for job seekers entering {target_market} — e.g. interview style, CV format, networking norms",
  "work_permit_note": "{permit_note_instruction}",
  "tips": [
    "specific tip for positioning in the {target_market} market",
    "second specific tip",
    "third specific tip"
  ]
}}

Rules:
- local_title must use terminology local recruiters actually use in {target_market}
- keywords must reflect in-demand skills and tools for {target_market} in 2025
- salary must reflect the realistic range for {target_role} seniority in {target_market}
- cultural_tip must be concrete and specific to {target_market} workplace culture — not generic advice
- work_permit_note must reference the actual visa/permit pathway relevant to someone from {previous_country} targeting {target_market}
"""

_RESUME_PROMPT = """
You are an expert resume coach specializing in helping professionals adapt their resumes for global markets.
Respond with ONLY valid JSON — no markdown, no backticks, no extra text.

Translate this resume for the {target_market} job market:

{resume_text}

Local Currency: {currency} ({currency_symbol})

Return this EXACT JSON structure:
{{
  "local_title": "best matching job title used in {target_market}",
  "summary_statement": "2-sentence professional summary in the style and English used in {target_market}",
  "keywords": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5"],
  "salary_min": <integer, annual {currency}>,
  "salary_max": <integer, annual {currency}>,
  "salary_currency": "{currency}",
  "formatting_tips": [
    "specific resume formatting tip for {target_market}",
    "second tip",
    "third tip"
  ],
  "cultural_tips": [
    "cultural adaptation tip for the {target_market} workplace",
    "second cultural tip"
  ]
}}
"""


def translate_skills(
    job_title: str,
    previous_country: str,
    target_role: str,
    target_market: str = "Canada",
) -> dict:
    """Convert international credentials to the target market equivalents."""
    market = _MARKETS.get(target_market, _MARKETS["Canada"])
    currency = market["currency"]
    currency_symbol = market["currency_symbol"]

    if market["permit_note"]:
        permit_note_instruction = (
            f"Describe the most relevant work permit or visa pathway for someone from "
            f"{previous_country} who wants to work in {target_market}. Be specific — "
            f"name the actual visa type (e.g. Express Entry, H-1B, Skilled Worker Visa). "
            f"Keep it to 1-2 sentences."
        )
    else:
        permit_note_instruction = (
            "This is a remote global role. Note that no specific work permit is required "
            "to work remotely, but the candidate should confirm local tax and contractor obligations."
        )

    prompt = _TRANSLATE_PROMPT.format(
        job_title=job_title,
        previous_country=previous_country,
        target_role=target_role,
        target_market=target_market,
        currency=currency,
        currency_symbol=currency_symbol,
        permit_note_instruction=permit_note_instruction,
    )
    result = generate_json(prompt)
    result["target_market"] = target_market
    result["ai_assisted"] = True
    return result


def translate_resume(resume_text: str, target_market: str = "Canada") -> dict:
    """Adapt a full resume for the target market."""
    market = _MARKETS.get(target_market, _MARKETS["Canada"])
    prompt = _RESUME_PROMPT.format(
        resume_text=resume_text[:4000],
        target_market=target_market,
        currency=market["currency"],
        currency_symbol=market["currency_symbol"],
    )
    result = generate_json(prompt)
    result["target_market"] = target_market
    result["ai_assisted"] = True
    return result
