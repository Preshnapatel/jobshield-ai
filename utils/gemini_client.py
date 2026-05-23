import os
import json
import re
from google import genai
from google.genai import types

_client = None
_MODEL = "gemini-flash-lite-latest"


def _get_client() -> genai.Client:
    global _client
    if _client is None:
        api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable is not set")
        _client = genai.Client(api_key=api_key)
    return _client


def _clean_json_text(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```json\s*", "", text)
    text = re.sub(r"^```\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def _fix_json(text: str) -> str:
    """Remove trailing commas before ] or } so strict json.loads accepts the output."""
    return re.sub(r",\s*([}\]])", r"\1", text)


def _parse_json(text: str) -> dict:
    """Try strict parse, then trailing-comma fix, then regex extraction."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    try:
        return json.loads(_fix_json(text))
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        fixed = _fix_json(match.group())
        return json.loads(fixed)
    raise ValueError("No valid JSON found in response")


def generate_json(prompt: str, max_tokens: int = 4096) -> dict:
    """Call Gemini and return parsed JSON. Falls back to Claude on failure."""
    try:
        client = _get_client()
        response = client.models.generate_content(
            model=_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are a helpful assistant. "
                    "Always respond with valid JSON only. "
                    "No markdown, no backticks, no extra text before or after the JSON."
                ),
                max_output_tokens=max_tokens,
            ),
        )
        text = _clean_json_text(response.text)
        return _parse_json(text)
    except (json.JSONDecodeError, ValueError):
        return _claude_fallback_json(prompt)
    except Exception:
        return _claude_fallback_json(prompt)


def generate_text(prompt: str) -> str:
    """Call Gemini and return plain text. Falls back to Claude on failure."""
    try:
        client = _get_client()
        response = client.models.generate_content(model=_MODEL, contents=prompt)
        return response.text
    except Exception:
        return _claude_fallback_text(prompt)


def _claude_fallback_json(prompt: str) -> dict:
    import anthropic

    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("Gemini failed and no ANTHROPIC_API_KEY fallback available")
    client = anthropic.Anthropic(api_key=key)
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=2048,
        system="You are a helpful assistant. Always respond with valid JSON only. No markdown, no backticks.",
        messages=[{"role": "user", "content": prompt}],
    )
    text = _clean_json_text(response.content[0].text)
    return _parse_json(text)


def _claude_fallback_text(prompt: str) -> str:
    import anthropic

    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        raise RuntimeError("Gemini failed and no ANTHROPIC_API_KEY fallback available")
    client = anthropic.Anthropic(api_key=key)
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.content[0].text
