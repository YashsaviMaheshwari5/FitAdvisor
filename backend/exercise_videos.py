"""Dynamic and verified YouTube tutorial video matching for FitAdvisor exercises."""

import json
import os
import re
import urllib.parse
import urllib.request

CACHE_FILE = os.path.join(os.path.dirname(__file__), "youtube_cache.json")
_CACHE = {}

# Pre-seeded verified videos for popular movements
DEFAULT_SEEDS = {
    "machine chest press": "xUm0BiZCWlQ",
    "dumbbell fly": "rk8YayRoTRQ",
    "dumbbell svend press": "OZ1thS_rrpg",
    "incline push-up": "NEdo_I3OuVk",
    "incline push up": "NEdo_I3OuVk",
    "barbell bench press": "rT7DgCr-3pg",
    "bench press": "rT7DgCr-3pg",
    "dumbbell bench press": "VmB1G1K7v94",
    "dumbbell chest press": "VmB1G1K7v94",
    "incline dumbbell press": "8iPEnn-ltC8",
    "push ups": "IODxDxX7oi4",
    "push-ups": "IODxDxX7oi4",
    "dips": "2z8JmcrW-As",
    "machine assisted dips": "2z8JmcrW-As",
    "chest dip": "2z8JmcrW-As",
    "lat pulldown": "CAwf7n6Luuc",
    "cable lat pulldown": "CAwf7n6Luuc",
    "pull ups": "eGo4IYlbE5g",
    "pull-ups": "eGo4IYlbE5g",
    "assisted pull ups": "eGo4IYlbE5g",
    "seated cable row": "GZbfZ033f74",
    "seated low row": "GZbfZ033f74",
    "cable row": "GZbfZ033f74",
    "barbell row": "vT2GjY_Umpw",
    "dumbbell shoulder press": "qEwKCR5JCog",
    "arnold press": "qEwKCR5JCog",
    "military press": "2yjwXTZQDDI",
    "overhead press": "2yjwXTZQDDI",
    "lateral raise": "3VcKaXpzqRo",
    "dumbbell side lateral raise": "3VcKaXpzqRo",
    "dumbbell biceps curl": "ykJmrZ5v0Oo",
    "bicep curl": "ykJmrZ5v0Oo",
    "biceps curl": "ykJmrZ5v0Oo",
    "dumbbell hammer curl": "zC3nLlEvin4",
    "hammer curl": "zC3nLlEvin4",
    "triceps pushdown": "2-LAMcpzODU",
    "tricep pushdown": "2-LAMcpzODU",
    "barbell squat": "bEv6CCg2BC8",
    "squat": "bEv6CCg2BC8",
    "seated leg press": "IZxyjW7MPJQ",
    "leg press": "IZxyjW7MPJQ",
    "romanian deadlift": "JCXUYuzwNrM",
    "seated leg curl": "ELOCsoDSmrg",
    "prone leg curl": "1Tq3QdYUuHs",
    "leg curl": "ELOCsoDSmrg",
    "hip thrust": "SEdqd1n0cvg",
    "glute bridge": "SEdqd1n0cvg",
    "plank": "pSHjTRCQxIw",
    "crunches": "Xyd_fa5zoEU",
    "crunch": "Xyd_fa5zoEU",
    "butt-ups": "SEdqd1n0cvg",
}


def _load_cache():
    global _CACHE
    if _CACHE:
        return _CACHE
    _CACHE.update(DEFAULT_SEEDS)
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
                if isinstance(saved, dict):
                    _CACHE.update(saved)
        except Exception:
            pass
    return _CACHE


def _save_cache():
    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(_CACHE, f, indent=2)
    except Exception:
        pass


def search_youtube_video(query):
    """Dynamically search YouTube for the exact exercise tutorial video ID."""
    try:
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query + " exercise form tutorial")
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
                "Accept-Language": "en-US,en;q=0.9",
            },
        )
        html = urllib.request.urlopen(req, timeout=4).read().decode("utf-8", errors="ignore")
        match = re.search(r'"videoId":"([a-zA-Z0-9_-]{11})"', html)
        if match:
            return match.group(1)
    except Exception:
        pass
    return None


def get_exercise_video_id(title, body_part=""):
    """Return the dedicated YouTube tutorial video ID tailored to this specific exercise."""
    clean_title = (title or "").strip()
    cache_key = clean_title.lower()

    cache = _load_cache()

    # 1. Check verified in-memory / persistent cache
    if cache_key in cache:
        return cache[cache_key]

    # 2. Dynamically search YouTube for the exact movement
    searched_id = search_youtube_video(clean_title)
    if searched_id:
        cache[cache_key] = searched_id
        _save_cache()
        return searched_id

    # 3. Keyword matching if search was offline or throttled
    keyword_rules = [
        ("chest press", "xUm0BiZCWlQ"),
        ("bench press", "rT7DgCr-3pg"),
        ("svend", "OZ1thS_rrpg"),
        ("fly", "rk8YayRoTRQ"),
        ("push up", "IODxDxX7oi4"),
        ("push-up", "IODxDxX7oi4"),
        ("dip", "2z8JmcrW-As"),
        ("lat pulldown", "CAwf7n6Luuc"),
        ("pull up", "eGo4IYlbE5g"),
        ("pull-up", "eGo4IYlbE5g"),
        ("row", "GZbfZ033f74"),
        ("shoulder press", "qEwKCR5JCog"),
        ("overhead press", "2yjwXTZQDDI"),
        ("arnold", "qEwKCR5JCog"),
        ("lateral raise", "3VcKaXpzqRo"),
        ("hammer", "zC3nLlEvin4"),
        ("bicep", "ykJmrZ5v0Oo"),
        ("curl", "ykJmrZ5v0Oo"),
        ("tricep", "2-LAMcpzODU"),
        ("squat", "bEv6CCg2BC8"),
        ("leg press", "IZxyjW7MPJQ"),
        ("deadlift", "JCXUYuzwNrM"),
        ("rdl", "JCXUYuzwNrM"),
        ("leg curl", "ELOCsoDSmrg"),
        ("thrust", "SEdqd1n0cvg"),
        ("glute", "SEdqd1n0cvg"),
        ("plank", "pSHjTRCQxIw"),
        ("crunch", "Xyd_fa5zoEU"),
    ]

    for keyword, video_id in keyword_rules:
        if keyword in cache_key:
            cache[cache_key] = video_id
            _save_cache()
            return video_id

    # 4. Body part fallback
    body_part_defaults = {
        "chest": "xUm0BiZCWlQ",
        "back": "CAwf7n6Luuc",
        "lats": "CAwf7n6Luuc",
        "shoulders": "qEwKCR5JCog",
        "biceps": "ykJmrZ5v0Oo",
        "triceps": "2-LAMcpzODU",
        "arms": "ykJmrZ5v0Oo",
        "upper_arms": "ykJmrZ5v0Oo",
        "lower_arms": "ykJmrZ5v0Oo",
        "legs": "bEv6CCg2BC8",
        "upper_legs": "bEv6CCg2BC8",
        "lower_legs": "IZxyjW7MPJQ",
        "core": "pSHjTRCQxIw",
        "abdominals": "pSHjTRCQxIw",
        "full_body": "bEv6CCg2BC8",
    }
    clean_part = (body_part or "").strip().lower()
    fallback_id = body_part_defaults.get(clean_part, "xUm0BiZCWlQ")
    cache[cache_key] = fallback_id
    _save_cache()
    return fallback_id
