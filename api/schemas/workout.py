from typing import Optional

from pydantic import BaseModel


class WorkoutBase(BaseModel):
    name: str
    description: Optional[str] = None


class WorkoutCreate(WorkoutBase):
    pass


class WorkoutOut(WorkoutBase):
    id: int
    user_id: int
