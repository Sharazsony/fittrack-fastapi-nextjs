from pathlib import Path
from typing import Annotated
from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from passlib.context import CryptContext
from jose import JWTError, jwt
from dotenv import load_dotenv
import os
from .database import SessionLocal

load_dotenv(Path(__file__).resolve().parent / ".env")

SECRET_KEY = os.getenv("AUTH_SECRET_KEY")
ALGORITHM = os.getenv("AUTH_ALGORITHM")
API_URL = os.getenv("API_URL")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
#/////////////////////    what i want, where do i get if from 
db_dependency = Annotated[Session, Depends(get_db)]

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
# Users can obtain JWT tokens from this endpoint.
oauth2_bearer = OAuth2PasswordBearer(tokenUrl = 'auth/token')

# It reads: purpose of OAuth2PasswordBearer

# Authorization: Bearer eyJhbGciOiJIUzI1NiIs...

# and extracts:

# eyJhbGciOiJIUzI1NiIs...

# from it.

oauth2_bearer_dependency = Annotated[str, Depends(oauth2_bearer)]

async def get_current_user(token: oauth2_bearer_dependency):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("user_id")
        if username is None or user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        return {"username": username, "user_id": user_id}
    except JWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        ) from exc


# oauth2_bearer()
#         ↓
# get_current_user()
#         ↓
# get_workouts()

user_dependency = Annotated[dict, Depends(get_current_user)]