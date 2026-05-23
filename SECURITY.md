# Security and Privacy — VeraJob

## Data Handling
- Zero personal data stored
- Job postings processed in memory only
- No user accounts or tracking
- Session data cleared after each use

## Legal Compliance
- PIPEDA compliant (Canadian privacy law)
- Only public legally accessible data used
- No platform ToS violations
- No scraping of protected platforms

## Data Sources
- WHOIS API: public domain registry
- Google Gemini: AI analysis (data not retained)
- JSearch: licensed job aggregator (RapidAPI)

## Responsible AI
- AI informs decisions, users decide
- All scores include specific cited evidence
- No discriminatory signals used
- Every response labelled as AI-assisted

## Security Controls
- All API keys via environment variables only
- Never hardcoded in any file
- Input validation: max 10,000 characters
- Rate limiting: 10-second cooldown per IP
- SQLite caches only company domain results — never user data
- CORS restricted to known frontend origins in production
