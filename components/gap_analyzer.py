from utils.gemini_client import generate_json

_GAP_PROMPT = """
You are an expert career coach helping a job seeker apply smarter.
Respond with ONLY valid JSON — no markdown, no backticks, no extra text.

Resume / Profile:
{resume_text}

Job Posting:
{job_text}

Return this EXACT JSON structure:
{{
  "match_score": <integer 0-100>,
  "match_explanation": "2-sentence explanation of why this exact score — cite specific overlaps and gaps",

  "matching_skills": [
    "skill the candidate has that the job explicitly requires",
    "second matching skill",
    "third matching skill"
  ],
  "missing_skills": [
    "skill the job requires that the resume lacks",
    "second missing skill",
    "third missing skill"
  ],

  "hidden_strengths": [
    {{
      "strength": "transferable skill or experience the candidate might overlook",
      "why_it_matters": "why this is relevant to the specific job — cite job requirement"
    }},
    {{
      "strength": "second hidden strength",
      "why_it_matters": "why it matters for this role"
    }},
    {{
      "strength": "third hidden strength",
      "why_it_matters": "why it matters for this role"
    }}
  ],

  "gap_bridges": [
    {{
      "gap": "the specific missing skill or qualification",
      "suggestion": "concrete action to close this gap in under 4 weeks",
      "resource": "specific free resource — course name on Coursera/edX/YouTube/LinkedIn Learning, or official docs URL"
    }},
    {{
      "gap": "second gap",
      "suggestion": "how to close it",
      "resource": "free resource link or name"
    }},
    {{
      "gap": "third gap",
      "suggestion": "how to close it",
      "resource": "free resource link or name"
    }}
  ],

  "tailored_bullets": [
    "rewritten resume bullet using exact keywords from this job posting — action verb + achievement + metric",
    "second tailored bullet targeting a different requirement in this job",
    "third tailored bullet",
    "fourth tailored bullet",
    "fifth tailored bullet"
  ],

  "cover_letter_opening": "one compelling opening sentence — mention the company name and specific role — show you understand what they need",

  "cold_email": {{
    "subject": "email subject line under 8 words — specific and compelling",
    "body": "cold email body under 100 words — professional tone — no placeholders like [Name] — ready to send — end with a specific ask"
  }},

  "linkedin_message": "LinkedIn connection request message under 300 characters — no placeholders — mention the specific role and one genuine reason for connecting",

  "interview_questions": [
    {{
      "question": "likely interview question based on the job requirements",
      "suggested_answer": "2-3 sentence suggested answer tailored to the candidate's actual background from their resume — use STAR format where appropriate — no placeholders"
    }},
    {{
      "question": "second likely question targeting a gap or challenge area",
      "suggested_answer": "tailored answer using the candidate's real experience"
    }},
    {{
      "question": "third likely question — a technical or role-specific one",
      "suggested_answer": "tailored answer"
    }}
  ]
}}

Rules:
- match_score must reflect genuine alignment — do not inflate
- hidden_strengths must cite evidence from the resume, not generic compliments
- gap_bridges resources must be real, specific, and free — name the course or link (e.g. "Google Data Analytics on Coursera", "https://docs.python.org")
- cold_email body must be ready to copy-paste — no brackets or placeholders
- linkedin_message must be under 300 characters and feel human
- interview questions must be specific to this exact job posting, not generic
- suggested_answers must use the candidate's actual background from the resume
"""


def analyze_gap(resume_text: str, job_text: str) -> dict:
    """Full Apply Smarter Kit: gap analysis, hidden strengths, bridges, and outreach templates."""
    prompt = _GAP_PROMPT.format(
        resume_text=resume_text[:3000],
        job_text=job_text[:3000],
    )
    result = generate_json(prompt)
    result["ai_assisted"] = True
    return result
