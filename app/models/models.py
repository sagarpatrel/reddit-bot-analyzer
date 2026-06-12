from sqlalchemy import Column, Integer, String, JSON, DateTime
from datetime import datetime
from app.db.database import Base


class UserInsight(Base):
    __tablename__ = "user_insights"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)

    top_subreddits = Column(JSON)
    interests = Column(JSON)

    active_hours = Column(String)
    sentiment = Column(String)
    predicted_location = Column(String)
    predicted_company = Column(String)

    post_count = Column(Integer)
    comment_count = Column(Integer)

    activity_score = Column(Integer)

    last_updated = Column(DateTime, default=datetime.utcnow)
