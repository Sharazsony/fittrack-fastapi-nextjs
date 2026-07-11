from typing import List, Optional

from pydantic import BaseModel


class RoutineBase(BaseModel):
    name: str
    description: Optional[str] = None


class RoutineCreate(RoutineBase):
    workout_ids: List[int] = []


class RoutineOut(RoutineBase):
    id: int
    user_id: int
    workout_ids: List[int] = []
