from fastapi import APIRouter, HTTPException, status

from ..deps import db_dependency, user_dependency
from ..model import Workout
from ..schemas.workout import WorkoutCreate, WorkoutOut

router = APIRouter(prefix="/workouts", tags=["workouts"])


@router.get("/{workout_id}", response_model=WorkoutOut)
def get_workout(db: db_dependency, user: user_dependency, workout_id: int):
    try:
        workout = (
            db.query(Workout)
            .filter(Workout.id == workout_id, Workout.user_id == user.get("user_id"))
            .first()
        )
        if not workout:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workout not found")
        return workout
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Unable to fetch workout") from exc


@router.get("/", response_model=list[WorkoutOut])
def get_workouts(db: db_dependency, user: user_dependency):
    try:
        return db.query(Workout).filter(Workout.user_id == user.get("user_id")).all()
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Unable to fetch workouts") from exc


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=WorkoutOut)
def create_workout(db: db_dependency, user: user_dependency, workout: WorkoutCreate):
    try:
        db_workout = Workout(**workout.model_dump(), user_id=user.get("user_id"))
        db.add(db_workout)
        db.commit()
        db.refresh(db_workout)
        return db_workout
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unable to create workout") from exc


@router.delete("/{workout_id}", response_model=WorkoutOut)
def delete_workout(db: db_dependency, user: user_dependency, workout_id: int):
    try:
        db_workout = (
            db.query(Workout)
            .filter(Workout.id == workout_id, Workout.user_id == user.get("user_id"))
            .first()
        )
        if not db_workout:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workout not found")
        db.delete(db_workout)
        db.commit()
        return db_workout
    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Unable to delete workout") from exc

