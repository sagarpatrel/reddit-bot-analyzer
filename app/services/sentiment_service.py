from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from app.services.claude_service import get_claude_sentiment

analyzer = SentimentIntensityAnalyzer()


def get_sentiment(texts: list[str]) -> str:
    if not texts:
        return "neutral"

    # Try Claude first for better accuracy
    claude_sentiment = get_claude_sentiment(texts)
    if claude_sentiment:
        return claude_sentiment

    # Fall back to VADER (offline, always works)
    scores = []
    for text in texts:
        if text.strip():
            score = analyzer.polarity_scores(text)
            scores.append(score["compound"])

    if not scores:
        return "neutral"

    avg = sum(scores) / len(scores)

    if avg > 0.05:
        return "positive"
    if avg < -0.05:
        return "negative"
    return "neutral"
