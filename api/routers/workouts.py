from typing import Optional

from fastapi import APIRouter, status
from pydantic import BaseModel

from ..deps import db_dependency, user_dependency
from ..model import Workout

router = APIRouter(prefix="/workouts", tags=["workouts"])


class WorkoutBase(BaseModel):
    name: str
    description: Optional[str] = None


class WorkoutCreate(WorkoutBase):
    pass


@router.get("/{workout_id}")
def get_workout(db: db_dependency, user: user_dependency, workout_id: int):
    return (
        db.query(Workout)
        .filter(Workout.id == workout_id, Workout.user_id == user.get("user_id"))
        .first()
    )


@router.get("/")
def get_workouts(db: db_dependency, user: user_dependency):
    return db.query(Workout).filter(Workout.user_id == user.get("user_id")).all()


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_workout(db: db_dependency, user: user_dependency, workout: WorkoutCreate):
    db_workout = Workout(**workout.model_dump(), user_id=user.get("user_id"))
    db.add(db_workout)
    db.commit()
    db.refresh(db_workout)
    return db_workout


@router.delete("/{workout_id}")
def delete_workout(db: db_dependency, user: user_dependency, workout_id: int):
    db_workout = (
        db.query(Workout)
        .filter(Workout.id == workout_id, Workout.user_id == user.get("user_id"))
        .first()
    )
    if db_workout:
        db.delete(db_workout)
        db.commit()
    return db_workout

