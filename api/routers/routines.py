from typing import List, Optional

from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy.orm import joinedload

from ..deps import db_dependency, user_dependency
from ..model import Routine, Workout

router = APIRouter(prefix="/routines", tags=["routines"])

class RoutineBase(BaseModel):
    name: str
    description: Optional[str] = None
class RoutineCreate(RoutineBase):
    work: List[int]= []  # List of workout IDs to associate with the routine

@router.get("/")
def get_routines(db: db_dependency, user: user_dependency):
    return db.query(Routine).options(joinedload(Routine.workouts)).filter(Routine.user_id == user.get("user_id")).all()

@router.post("/", status_code=201)
def create_routine(db: db_dependency, user: user_dependency, routine: RoutineCreate):
    db_routine = Routine(
        name=routine.name,
        description=routine.description,
        user_id=user.get("user_id"),
    )
    for workout_id in routine.work:
        workout = (
            db.query(Workout)
            .filter(Workout.id == workout_id, Workout.user_id == user.get("user_id"))
            .first()
        )
        if workout:
            db_routine.workouts.append(workout)
    db.add(db_routine)
    db.commit()
    db.refresh(db_routine)
    return db_routine

@router.delete("/{routine_id}")
def delete_routine(db: db_dependency, user: user_dependency, routine_id: int):
    db_routine = db.query(Routine).filter(Routine.id == routine_id).first()
    if db_routine:
        db.delete(db_routine)
        db.commit()
    return db_routine

