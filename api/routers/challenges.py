from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, HTTPException, status

from ..deps import db_dependency, user_dependency
from ..model import Challenge
from ..schemas.challenge import ChallengeCreate, ChallengeOut
from ..sse_manager import PUBLIC_CHALLENGES_CHANNEL, sse_manager

router = APIRouter(prefix="/challenges", tags=["challenges"])


@router.get("/", response_model=List[ChallengeOut])
def list_challenges(db: db_dependency, user: user_dependency):
    return db.query(Challenge).order_by(Challenge.created_at.desc()).all()


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=ChallengeOut)
async def create_challenge(db: db_dependency, user: user_dependency, payload: ChallengeCreate):
    challenge = Challenge(
        user_id=user.get("user_id"),
        username=user.get("username"),
        title=payload.title,
        description=payload.description,
        created_at=datetime.now(timezone.utc),
    )
    db.add(challenge)
    db.commit()
    db.refresh(challenge)

    await sse_manager.publish(
        PUBLIC_CHALLENGES_CHANNEL,
        "challenge_created",
        {
            "id": challenge.id,
            "user_id": challenge.user_id,
            "username": challenge.username,
            "title": challenge.title,
            "description": challenge.description,
            "created_at": challenge.created_at.isoformat(),
        },
    )

    return challenge


@router.delete("/{challenge_id}", status_code=status.HTTP_200_OK)
async def delete_challenge(db: db_dependency, user: user_dependency, challenge_id: int):
    challenge = db.query(Challenge).filter(Challenge.id == challenge_id).first()
    if not challenge:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Challenge not found")

    if challenge.user_id != user.get("user_id"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to delete this challenge")

    db.delete(challenge)
    db.commit()

    await sse_manager.publish(
        PUBLIC_CHALLENGES_CHANNEL,
        "challenge_deleted",
        {"id": challenge_id},
    )

    return {"message": "Challenge deleted"}
