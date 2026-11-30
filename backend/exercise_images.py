"""Find movement-specific visuals from the public wger exercise catalogue."""

import base64
import functools
import hashlib
import json
import os
from pathlib import Path
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

WGER_EXERCISE_INFO_URL = "https://wger.de/api/v2/exerciseinfo/?limit=1000"
GENERATED_IMAGE_DIR = Path(__file__).parent.parent / "frontend" / "static" / "generated_exercises"


def _normalise(title):
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()


@functools.lru_cache(maxsize=1)
def _title_to_image():
    try:
        with urlopen(WGER_EXERCISE_INFO_URL, timeout=8) as response:
            results = json.load(response).get("results", [])
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError):
        return {}

    image_index = {}
    for exercise in results:
        images = exercise.get("images", [])
        if not images:
            continue
        image_url = images[0].get("image")
        if not image_url:
            continue
        for translation in exercise.get("translations", []):
            title = translation.get("name")
            if title:
                image_index.setdefault(_normalise(title), image_url)
    return image_index


def get_exercise_image(title):
    normalised_title = _normalise(title)
    image_index = _title_to_image()
    exact_image = image_index.get(normalised_title)
    if exact_image:
        return exact_image

    candidates = [
        (len(candidate), image_url)
        for candidate, image_url in image_index.items()
        if len(candidate.split()) >= 2 and candidate in normalised_title
    ]
    related_image = max(candidates, default=(0, None))[1]
    return related_image or _generate_with_grok(title)


def _generate_with_grok(title):
    if os.environ.get("GENERATE_EXERCISE_IMAGES") != "1":
        return None
    api_key = os.environ.get("XAI_API_KEY")
    if not api_key:
        return None

    safe_name = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:70]
    filename = f"{safe_name}-{hashlib.sha256(title.encode()).hexdigest()[:10]}.png"
    output_path = GENERATED_IMAGE_DIR / filename
    if output_path.is_file():
        return f"/static/generated_exercises/{filename}"

    prompt = (
        f"A clear, anatomically correct fitness demonstration of the exercise '{title}'. "
        "Show one adult performing the named movement with safe form in a modern gym. "
        "Wide 3:2 fitness editorial photo, full body and equipment visible. No text, logos, or watermark."
    )
    payload = json.dumps({
        "model": "grok-imagine-image-2.0",
        "prompt": prompt,
        "aspect_ratio": "3:2",
        "quality": "low",
        "response_format": "b64_json",
        "n": 1,
    }).encode("utf-8")
    request = Request(
        "https://api.x.ai/v1/images/generations",
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=60) as response:
            image_data = json.load(response)["data"][0]["b64_json"]
        GENERATED_IMAGE_DIR.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(base64.b64decode(image_data))
        return f"/static/generated_exercises/{filename}"
    except (HTTPError, URLError, TimeoutError, KeyError, IndexError, ValueError, json.JSONDecodeError):
        return None
