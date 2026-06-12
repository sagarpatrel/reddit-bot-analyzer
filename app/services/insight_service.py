from collections import Counter
from datetime import datetime

from app.services.claude_service import (
    get_claude_interests,
    get_claude_profile,
)
from app.services.sentiment_service import get_sentiment


INTEREST_MAPPING = {
    "programming": "Tech",
    "python": "Tech",
    "vuejs": "Frontend",
    "webdev": "Software Development",
    "javascript": "Software Development",
    "developersindia": "Software Development",
    "deloitteusi": "Corporate Career",
    "askindianmen": "Social Discussions",
    "stocks": "Finance",
    "investing": "Finance",
    "gaming": "Gaming",
    "science": "Science",
    "news": "News",
    "worldnews": "News",
}


def generate_insights(username: str, reddit_data):
    children = reddit_data.get("data", {}).get("children", [])

    subreddit_counter = Counter()
    texts = []
    hours = []
    post_count = 0
    comment_count = 0
    interests = set()

    for item in children:
        data = item.get("data", {})
        item_kind = item.get("kind")

        subreddit = data.get("subreddit")
        if subreddit:
            subreddit_counter[subreddit] += 1

        text_parts = [
            data.get("title"),
            data.get("selftext"),
            data.get("body"),
        ]
        body = " ".join(part for part in text_parts if part)
        texts.append(body)

        created = data.get("created_utc")
        if created:
            hour = datetime.fromtimestamp(created).hour
            hours.append(hour)

        if item_kind == "t3":
            post_count += 1
        elif item_kind == "t1":
            comment_count += 1
        elif data.get("title") or data.get("selftext"):
            post_count += 1
        else:
            comment_count += 1

        if subreddit:
            mapped_interest = INTEREST_MAPPING.get(subreddit.lower())
            if mapped_interest:
                interests.add(mapped_interest)

    top_subreddits = [sub for sub, _ in subreddit_counter.most_common(3)]

    # Use Claude for AI-powered predictions
    claude_interests = get_claude_interests(texts)
    if claude_interests:
        interests.update(claude_interests)

    profile = get_claude_profile(texts)
    sentiment = get_sentiment(texts)

    if hours:
        hour_counter = Counter(hours)
        most_active_hour = hour_counter.most_common(1)[0][0]

        if 5 <= most_active_hour < 12:
            active_hours = "Mostly active in mornings"
        elif 12 <= most_active_hour < 17:
            active_hours = "Mostly active in afternoons"
        elif 17 <= most_active_hour < 22:
            active_hours = "Mostly active in evenings"
        else:
            active_hours = "Mostly active at night"
    else:
        active_hours = "Unknown"

    activity_score = min(post_count + comment_count, 100)

    return {
        "username": username,
        "top_subreddits": top_subreddits,
        "interests": list(interests),
        "active_hours": active_hours,
        "sentiment": sentiment,
        "predicted_location": profile["predicted_location"],
        "predicted_company": profile["predicted_company"],
        "post_count": post_count,
        "comment_count": comment_count,
        "activity_score": activity_score
    }
