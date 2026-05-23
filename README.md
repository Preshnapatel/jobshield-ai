# JobShield AI — Know Before You Apply

AI-powered remote job verification engine — Scale Without Borders AI Hackathon 2025.

> **Not AI opinion. Real evidence. Built for real people.**

---

## The Problem

Job seekers — especially newcomers — waste hours applying to fake, expired, or exploitative remote jobs. JobShield AI verifies job quality in seconds using real public data, not guesswork.

**Three layers of harm we solve:**
1. **Fake Jobs** — Scam postings that steal time and personal data
2. **Ghost Jobs** — Real listings nobody is monitoring — you never hear back
3. **Poor Quality Jobs** — Exploitative pay, unreasonable scope, misleading titles

---

## VERA Score

Every job gets a score from 0–100 across 4 independent signals:

| Signal | What it measures |
|--------|-----------------|
| **REAL** | Is this a genuine job from a real company? (domain age, email check) |
| **ACTIVE** | Is anyone actually monitoring this posting? |
| **FAIR** | Is the pay and workload reasonable? |
| **CREDIBLE** | Does the company have legitimate standing? (Glassdoor rating) |

| Score | Meaning |
|-------|---------|
| 80–100 | Apply with confidence |
| 60–79 | Research more before applying |
| 40–59 | Several concerns — investigate thoroughly |
| 0–39 | Strong indicators of scam or ghost job |

---

## Features

### Step 1 — Career DNA Scanner
Paste anything — resume, LinkedIn bio, a paragraph — and get a structured career profile extracted automatically:
- Seniority level, years of experience, industry
- Top skills and tools
- Salary expectation range (USD)
- Hidden strengths and profile completeness score

### Step 2 — Global Career Passport
Translate your credentials into any of 9 target job markets:
- **Canada, USA, UK, Australia, Germany, Netherlands, Singapore, UAE, Remote Global**
- Local job title equivalent (what recruiters actually search for)
- Salary range in local currency
- In-demand keywords for that market
- One cultural tip specific to that country
- Work permit / visa pathway note

### Step 3 — Job Feed
Live remote job listings via JSearch API. Falls back to 15 curated demo jobs (5 high-quality, 5 ghost, 5 scam) when the API is unavailable.

### Step 4 — Job Verifier
Paste any job posting text and run it through WHOIS + Hunter.io + SerpAPI + Gemini to return:
- 4 individual scores with cited evidence
- Red flags and green flags with exact quotes
- Text highlights (which phrases are suspicious / positive)
- Raw evidence block (WHOIS data, email check result, Glassdoor rating)

### Step 5 — Apply Smarter Kit
Full application toolkit from a single resume + job posting pair:
- Smart match score with explanation
- Hidden strengths you should mention (cited from your resume)
- Gap bridge suggestions with specific free resource links
- 5 tailored resume bullets using exact keywords from the job
- Cover letter opening line
- Cold email (subject + ready-to-send body, no placeholders)
- LinkedIn connection message (under 300 characters)
- 3 likely interview questions with tailored suggested answers

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Product info |
| GET | `/health` | Health check + timestamp |
| GET | `/supported-markets` | List all 9 supported target markets |
| POST | `/scan-profile` | Career DNA Scanner — any freeform text input |
| POST | `/translate-skills` | Global Career Passport — credentials to any market |
| POST | `/translate-resume` | Adapt full resume for any market |
| POST | `/verify-job` | 4-signal VERA Score for any job posting |
| POST | `/analyze-gap` | Full Apply Smarter Kit |
| GET | `/fetch-jobs` | Live or demo job listings |
| GET | `/check-domain` | Raw WHOIS result for any domain |

Interactive docs: `http://localhost:8000/docs`

---

## Tech Stack

| Layer | Tool |
|-------|------|
| Backend | FastAPI + Uvicorn |
| AI Primary | Google Gemini (`gemini-flash-lite-latest`) |
| AI Fallback | Anthropic Claude (`claude-haiku-4-5`) |
| Job Data | JSearch API (RapidAPI) + backup JSON |
| Domain Check | python-whois |
| Email Verify | Hunter.io API |
| Company / Reviews | SerpAPI (Glassdoor) |
| Rate Limiting | Custom in-memory (10s cooldown per IP) |

---

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Copy env template and fill in your keys
cp .env.example .env

# 3. Run locally
uvicorn main:app --reload --port 8000
```

Open `http://localhost:8000/docs` to explore and test all endpoints.

### API Keys

| Key | Required | Where to get |
|-----|----------|--------------|
| `GOOGLE_API_KEY` | Yes | aistudio.google.com/app/apikey |
| `ANTHROPIC_API_KEY` | No (fallback only) | console.anthropic.com |
| `JSEARCH_API_KEY` | No (has backup) | rapidapi.com — JSearch |
| `HUNTER_API_KEY` | No (degrades gracefully) | hunter.io |
| `SERPAPI_KEY` | No (degrades gracefully) | serpapi.com |

Only `GOOGLE_API_KEY` is required. All other APIs degrade gracefully when keys are absent.

---

## Project Structure

```
jobshield-ai-main/
├── main.py                   ← FastAPI app — all endpoints
├── requirements.txt
├── .env.example              ← API key template (no real keys)
├── components/
│   ├── profile_builder.py    ← Career DNA Scanner (freeform → structured profile)
│   ├── skill_translator.py   ← Global Career Passport (9 markets, local currency)
│   ├── job_fetcher.py        ← JSearch API + backup_jobs.json fallback
│   ├── verifier.py           ← 4-signal VERA Score engine
│   └── gap_analyzer.py       ← Apply Smarter Kit (match + outreach + interview prep)
├── utils/
│   ├── gemini_client.py      ← Gemini wrapper with Claude fallback
│   ├── whois_check.py        ← Domain age + trust score
│   ├── hunter_check.py       ← Recruiter email verification
│   ├── serp_check.py         ← Glassdoor rating via SerpAPI
│   └── rate_limiter.py       ← 10s cooldown per IP
└── data/
    └── backup_jobs.json      ← 15 demo jobs (5 clean, 5 ghost, 5 scam)
```

---

## Privacy & Security

- No user resume text is ever stored
- No job posting text is ever stored
- All API keys loaded via environment variables only — never hardcoded
- Rate limiting: 10-second cooldown per IP on the verify endpoint
- Every response includes an `evidence` block and `ai_assisted: true` flag
- User always makes the final decision

---

## Built By

**Vidhi and Preshana** — Scale Without Borders AI Hackathon 2025

*Built by a newcomer, for newcomers.*
