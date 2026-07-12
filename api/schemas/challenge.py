from datetime import datetime

from pydantic import BaseModel


class ChallengeCreate(BaseModel):
    title: str
    description: str


class ChallengeOut(ChallengeCreate):
    id: int
    user_id: int
    username: str
    created_at: datetime
