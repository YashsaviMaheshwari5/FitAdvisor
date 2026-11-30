"""Optional OpenRouter-powered fitness coaching tip."""

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import config  # Load the local .env before reading OpenRouter settings.


OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODEL = os.environ.get(
    "OPENROUTER_MODEL", "minimax/minimax-m3.1-flash:free"
)


def get_ai_tip(profile, bmi, weekly_plan):
    """Return one concise coaching tip, or None when OpenRouter is unavailable."""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        return None

    prompt = (
        "Give one brief, safe fitness coaching tip under 60 words. "
        "Do not diagnose, prescribe treatment, or make medical claims. "
        f"Goal: {profile['goal']}; level: {profile['level']}; BMI: {bmi}; "
        f"training days: {len(weekly_plan)}; focuses: "
        f"{[day['focus'] for day in weekly_plan]}."
    )
    payload = json.dumps({
        "model": OPENROUTER_MODEL,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")
    request = Request(
        OPENROUTER_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=20) as response:
            content = json.load(response)["choices"][0]["message"]["content"]
            return content.strip() if content else None
    except (HTTPError, URLError, KeyError, IndexError, TypeError, json.JSONDecodeError):
        return None
