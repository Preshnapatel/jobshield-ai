import os
from datetime import datetime

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, field_validator

from components.gap_analyzer import analyze_gap
from components.job_fetcher import fetch_jobs
from components.profile_builder import scan_profile
from components.skill_translator import translate_skills, translate_resume, SUPPORTED_MARKETS
from components.verifier import verify_job
from utils.rate_limiter import check_rate_limit, update_rate_limit
from utils.whois_check import check_domain

load_dotenv()

app = FastAPI(
    title="VeraJob API",
    description="Know Before You Apply — AI-powered remote job verification",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Pydantic models ──────────────────────────────────────────────────────────

class JobRequest(BaseModel):
    job_text: str

    @field_validator("job_text")
    @classmethod
    def validate_job_text(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 50:
            raise ValueError("Job text must be at least 50 characters")
        if len(v) > 10_000:
            raise ValueError("Job text must not exceed 10,000 characters")
        return v


class ProfileScanRequest(BaseModel):
    input_text: str

    @field_validator("input_text")
    @classmethod
    def validate_input(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 10:
            raise ValueError("Input text must be at least 10 characters")
        if len(v) > 10_000:
            raise ValueError("Input text must not exceed 10,000 characters")
        return v


class ProfileRequest(BaseModel):
    job_title: str
    previous_country: str
    target_role: str
    target_market: str = "Canada"

    @field_validator("job_title", "previous_country", "target_role")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Field cannot be empty")
        return v.strip()

    @field_validator("target_market")
    @classmethod
    def validate_market(cls, v: str) -> str:
        if v not in SUPPORTED_MARKETS:
            raise ValueError(f"target_market must be one of: {', '.join(SUPPORTED_MARKETS)}")
        return v


class ResumeRequest(BaseModel):
    resume_text: str
    job_text: str

    @field_validator("resume_text", "job_text")
    @classmethod
    def validate_fields(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Field cannot be empty")
        if len(v) > 10_000:
            raise ValueError("Field must not exceed 10,000 characters")
        return v


# ── Helper ───────────────────────────────────────────────────────────────────

def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


# ── Endpoints ────────────────────────────────────────────────────────────────

@app.get("/")
def root():
    return {
        "product": "VeraJob",
        "tagline": "Know Before You Apply",
        "status": "running",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat() + "Z"}


@app.post("/verify-job")
def verify_job_endpoint(body: JobRequest, request: Request):
    client_id = _client_ip(request)
    if not check_rate_limit(client_id):
        raise HTTPException(
            status_code=429,
            detail="Too many requests — please wait 10 seconds before retrying",
        )
    update_rate_limit(client_id)
    try:
        result = verify_job(body.job_text)
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/scan-profile")
def scan_profile_endpoint(body: ProfileScanRequest):
    try:
        return scan_profile(body.input_text)
    except Exception:
        raise HTTPException(status_code=500, detail="Profile scan failed — please try again")


@app.get("/supported-markets")
def supported_markets_endpoint():
    return {"markets": SUPPORTED_MARKETS}


@app.post("/translate-skills")
def translate_skills_endpoint(body: ProfileRequest):
    try:
        return translate_skills(
            body.job_title,
            body.previous_country,
            body.target_role,
            body.target_market,
        )
    except Exception:
        raise HTTPException(status_code=500, detail="Translation failed — please try again")


@app.post("/translate-resume")
def translate_resume_endpoint(request: Request, body: dict):
    resume_text = (body.get("resume_text") or "").strip()
    if not resume_text:
        raise HTTPException(status_code=400, detail="resume_text is required")
    if len(resume_text) > 10_000:
        raise HTTPException(status_code=400, detail="resume_text must not exceed 10,000 characters")
    target_market = (body.get("target_market") or "Canada").strip()
    if target_market not in SUPPORTED_MARKETS:
        raise HTTPException(
            status_code=400,
            detail=f"target_market must be one of: {', '.join(SUPPORTED_MARKETS)}",
        )
    try:
        return translate_resume(resume_text, target_market)
    except Exception:
        raise HTTPException(status_code=500, detail="Resume translation failed — please try again")


@app.post("/analyze-gap")
def analyze_gap_endpoint(body: ResumeRequest):
    try:
        return analyze_gap(body.resume_text, body.job_text)
    except Exception:
        raise HTTPException(status_code=500, detail="Gap analysis failed — please try again")


@app.get("/fetch-jobs")
def fetch_jobs_endpoint(query: str = "software engineer remote Canada"):
    if not query.strip():
        raise HTTPException(status_code=400, detail="query parameter is required")
    try:
        return fetch_jobs(query.strip())
    except Exception:
        raise HTTPException(status_code=500, detail="Job fetch failed — please try again")


@app.get("/check-domain")
def check_domain_endpoint(domain: str):
    if not domain.strip():
        raise HTTPException(status_code=400, detail="domain parameter is required")
    try:
        return check_domain(domain.strip())
    except Exception:
        raise HTTPException(status_code=500, detail="Domain check failed — please try again")
