from utils.gemini_client import generate_json

_SCAN_PROMPT = """
You are a senior career analyst. Extract a structured professional profile from the text below.
The text may be a resume, a paragraph, a LinkedIn bio, bullet points, or any freeform description.
Respond with ONLY valid JSON — no markdown, no backticks, no extra text.

Input text:
{input_text}

Return this EXACT JSON structure:
{{
  "name": "person's name if found, otherwise null",
  "current_title": "most accurate current or most recent job title",
  "seniority": "one of: entry, mid, senior, lead, manager, director, executive",
  "years_experience": <integer — total years of relevant professional experience, estimate if not stated>,
  "industry": "primary industry (e.g. FinTech, Healthcare, SaaS, E-commerce, Manufacturing)",
  "skills": [
    "skill1", "skill2", "skill3", "skill4", "skill5",
    "skill6", "skill7", "skill8", "skill9", "skill10"
  ],
  "tools": ["tool or technology name", "second tool"],
  "education": "highest relevant qualification in one line, or null if not mentioned",
  "location": "city/country if mentioned, otherwise null",
  "languages": ["language1", "language2"],
  "salary_expectation_usd_min": <integer — estimated minimum annual USD based on profile, no symbols>,
  "salary_expectation_usd_max": <integer — estimated maximum annual USD based on profile, no symbols>,
  "career_summary": "2-sentence objective summary of who this person is and what they bring",
  "strengths": [
    "specific strength inferred from the profile with one-line explanation",
    "second strength",
    "third strength"
  ],
  "profile_completeness": <integer 0-100 — how much useful detail was in the input>
}}

Rules:
- skills must be specific and searchable (e.g. "Python" not "programming", "AWS S3" not "cloud")
- years_experience must be a single integer — estimate from context if not explicitly stated
- seniority must be one of the exact values listed above
- salary_expectation must reflect global remote market rates in 2025 USD
- strengths must be grounded in specific evidence from the input, not generic praise
- If the input is very short (< 50 words), still return a valid JSON with best estimates and lower profile_completeness
"""


def scan_profile(input_text: str) -> dict:
    """Extract a structured career profile from any freeform text input."""
    prompt = _SCAN_PROMPT.format(input_text=input_text[:5000])
    result = generate_json(prompt)
    result["ai_assisted"] = True
    return result
