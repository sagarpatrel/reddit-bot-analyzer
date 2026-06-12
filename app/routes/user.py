from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app.db.database import get_db
from app.models.models import UserInsight
from app.schemas.user_schema import UserInsightResponse

from app.services.reddit_service import fetch_user_data
from app.services.insight_service import generate_insights

from app.utils.helpers import is_cache_expired

router = APIRouter(prefix="/user", tags=["Users"])


@router.get("/{username}/history")
async def get_user_history(username: str):
    reddit_data = await fetch_user_data(username)

    if not reddit_data:
        raise HTTPException(status_code=404, detail="User not found")

    print(f"Returning full history for {username}:")
    print(reddit_data)

    return reddit_data


@router.get("/{username}", response_model=UserInsightResponse)
async def get_user_insights(
    username: str,
    refresh: bool = False,
    db: Session = Depends(get_db)
):

    existing_user = (
        db.query(UserInsight)
        .filter(UserInsight.username == username)
        .first()
    )

    if existing_user and not refresh and not is_cache_expired(existing_user.last_updated):
        return {
            "username": existing_user.username,
            "top_subreddits": existing_user.top_subreddits,
            "interests": existing_user.interests,
            "active_hours": existing_user.active_hours,
            "sentiment": existing_user.sentiment,
            "predicted_location": existing_user.predicted_location,
            "predicted_company": existing_user.predicted_company,
            "post_count": existing_user.post_count,
            "comment_count": existing_user.comment_count,
            "activity_score": existing_user.activity_score
        }

    reddit_data = await fetch_user_data(username)
    print(f"Fetched reddit_data for {username}:")
    print(reddit_data)

    if not reddit_data:
        raise HTTPException(status_code=404, detail="User not found")

    insights = generate_insights(username, reddit_data)
    # print('result data /user/', insights)


    if existing_user:
        existing_user.top_subreddits = insights["top_subreddits"]
        existing_user.interests = insights["interests"]
        existing_user.active_hours = insights["active_hours"]
        existing_user.sentiment = insights["sentiment"]
        existing_user.predicted_location = insights["predicted_location"]
        existing_user.predicted_company = insights["predicted_company"]
        existing_user.post_count = insights["post_count"]
        existing_user.comment_count = insights["comment_count"]
        existing_user.activity_score = insights["activity_score"]
        existing_user.last_updated = datetime.utcnow()

    else:
        new_user = UserInsight(
            username=insights["username"],
            top_subreddits=insights["top_subreddits"],
            interests=insights["interests"],
            active_hours=insights["active_hours"],
            sentiment=insights["sentiment"],
            predicted_location=insights["predicted_location"],
            predicted_company=insights["predicted_company"],
            post_count=insights["post_count"],
            comment_count=insights["comment_count"],
            activity_score=insights["activity_score"]
        )

        db.add(new_user)

    db.commit()

    return insights
