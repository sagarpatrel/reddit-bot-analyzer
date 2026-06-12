from pydantic import BaseModel
from typing import List, Optional


class UserInsightResponse(BaseModel):
    username: str
    top_subreddits: List[str]
    interests: List[str]
    active_hours: str
    sentiment: str
    predicted_location: Optional[str] = None
    predicted_company: Optional[str] = None
    post_count: int
    comment_count: int
    activity_score: int
