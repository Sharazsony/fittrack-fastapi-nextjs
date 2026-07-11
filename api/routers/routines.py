from fastapi import APIRouter, HTTPException, status
from sqlalchemy.orm import joinedload

from ..deps import db_dependency, user_dependency
from ..model import Routine, Workout
from ..schemas.routine import RoutineCreate, RoutineOut

router = APIRouter(prefix="/routines", tags=["routines"])


@router.get("/", response_model=list[RoutineOut])
def get_routines(db: db_dependency, user: user_dependency):
    try:
        return (
            db.query(Routine)
            .options(joinedload(Routine.workouts))
            .filter(Routine.user_id == user.get("user_id"))
            .all()
        )
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Unable to fetch routines") from exc


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=RoutineOut)
def create_routine(db: db_dependency, user: user_dependency, routine: RoutineCreate):
    try:
        db_routine = Routine(
            name=routine.name,
            description=routine.description,
            user_id=user.get("user_id"),
        )
        for workout_id in routine.workout_ids:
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
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unable to create routine") from exc


@router.delete("/{routine_id}", response_model=RoutineOut)
def delete_routine(db: db_dependency, user: user_dependency, routine_id: int):
    try:
        db_routine = db.query(Routine).filter(Routine.id == routine_id).first()
        if not db_routine:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Routine not found")
        db.delete(db_routine)
        db.commit()
        return db_routine
    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Unable to delete routine") from exc

