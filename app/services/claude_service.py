import os
import json
from typing import Any

import anthropic
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

MAX_TEXT_ITEMS = 30
MAX_TEXT_CHARS = 300

INTEREST_LABELS = [
    "Technology", "Software Development", "Frontend", "Finance",
    "Gaming", "Career", "Social Discussions", "News",
    "Science", "Entertainment", "Sports", "Education",
]


def _get_client() -> anthropic.Anthropic | None:
    if not ANTHROPIC_API_KEY:
        print("ANTHROPIC_API_KEY not set")
        return None
    return anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


def _clean_texts(
    texts: list[str],
    max_items: int = MAX_TEXT_ITEMS,
    max_chars: int = MAX_TEXT_CHARS
) -> list[str]:
    cleaned = []
    for text in texts:
        normalized = " ".join(str(text).split())
        if normalized:
            cleaned.append(normalized[:max_chars])
        if len(cleaned) >= max_items:
            break
    return cleaned


def _call_claude(prompt: str, max_tokens: int = 500) -> str | None:
    client = _get_client()
    if not client:
        return None
    try:
        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text.strip()
    except Exception as exc:
        print(f"Claude API error: {exc}")
        return None


def get_claude_sentiment(texts: list[str]) -> str | None:
    cleaned = _clean_texts(texts, max_items=20)
    if not cleaned:
        return None

    combined = "\n".join(f"- {t}" for t in cleaned)
    prompt = f"""Analyze the overall sentiment of these Reddit posts/comments and respond with ONLY one word: positive, negative, or neutral.

Posts/comments:
{combined}

Respond with only one word (positive/negative/neutral):"""

    result = _call_claude(prompt, max_tokens=10)
    if result:
        result = result.lower().strip()
        if "positive" in result:
            return "positive"
        if "negative" in result:
            return "negative"
        if "neutral" in result:
            return "neutral"
    return None


def get_claude_interests(texts: list[str]) -> list[str] | None:
    cleaned = _clean_texts(texts, max_items=25)
    if not cleaned:
        return None

    combined = "\n".join(f"- {t}" for t in cleaned[:20])
    labels_str = ", ".join(INTEREST_LABELS)

    prompt = f"""Based on these Reddit posts/comments, identify the top 3-5 interest categories that best describe this user.

Available categories: {labels_str}

Posts/comments:
{combined}

Respond with ONLY a JSON array of category names from the list above, e.g.: ["Technology", "Gaming"]
JSON array:"""

    result = _call_claude(prompt, max_tokens=100)
    if not result:
        return None

    try:
        # Strip markdown fences if present
        clean = result.replace("```json", "").replace("```", "").strip()
        interests = json.loads(clean)
        if isinstance(interests, list):
            return [i for i in interests if i in INTEREST_LABELS][:5]
    except Exception:
        pass
    return None


def get_claude_profile(texts: list[str]) -> dict[str, str | None]:
    cleaned = _clean_texts(texts, max_items=25, max_chars=400)
    if not cleaned:
        return {"predicted_location": None, "predicted_company": None}

    combined = "\n".join(f"- {t}" for t in cleaned[:20])

    prompt = f"""Analyze these Reddit posts/comments and predict the user's location and employer/company if possible.
Look for clues like: city/country mentions, timezone references, company names, job titles, local events, local slang, etc.

Posts/comments:
{combined}

Respond with ONLY a JSON object like this (use null if not detectable):
{{"predicted_location": "India" or null, "predicted_company": "Google" or null}}

JSON:"""

    result = _call_claude(prompt, max_tokens=100)
    if not result:
        return {"predicted_location": None, "predicted_company": None}

    try:
        clean = result.replace("```json", "").replace("```", "").strip()
        profile = json.loads(clean)
        return {
            "predicted_location": profile.get("predicted_location"),
            "predicted_company": profile.get("predicted_company"),
        }
    except Exception:
        pass

    return {"predicted_location": None, "predicted_company": None}
