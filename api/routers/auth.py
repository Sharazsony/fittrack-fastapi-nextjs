from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwt
from dotenv import load_dotenv
import os

from ..deps import db_dependency, bcrypt_context
from ..model import User
from ..schemas.auth import (
    LoginRequest,
    ResendOtpRequest,
    SendOtpRequest,
    TokenResponse,
    UserCreateRequest,
    VerifyOtpRequest,
)
from ..schemas.base import MessageResponse
from ..email_service import EmailSendError, send_otp_email
from ..otp_service import (
    MAX_OTP_ATTEMPTS,
    check_and_bump_rate_limit,
    generate_otp,
    hash_otp,
    is_otp_expired,
    verify_otp_hash,
)

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

router = APIRouter(prefix="/auth", tags=["auth"])
SECRET_KEY = os.getenv("AUTH_SECRET_KEY")
ALGORITHM = os.getenv("AUTH_ALGORITHM")


def authenticate_user(username: str, password: str, db: db_dependency):
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password, user.hashed_password):
        return False
    return user


def create_access_token(username: str, user_id: int, expires_delta: timedelta):
    payload = {"sub": username, "user_id": user_id}
    expire = datetime.now(timezone.utc) + expires_delta
    payload.update({"exp": expire})
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def issue_and_send_otp(user: User, db: db_dependency, raise_on_email_error: bool = False):
    allowed, seconds_left = check_and_bump_rate_limit(user)
    if not allowed:
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many OTP requests. Try again in {seconds_left} seconds.",
        )

    otp = generate_otp()
    user.otp_hash = hash_otp(otp)
    user.otp_created_at = datetime.now(timezone.utc)
    user.otp_attempts = 0
    db.commit()

    try:
        send_otp_email(user.email, otp)
        return True
    except EmailSendError as exc:
        if raise_on_email_error:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Could not send verification email. Please try again shortly.",
            ) from exc
        return False


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=MessageResponse)
async def create_user(create_user_request: UserCreateRequest, db: db_dependency):
    try:
        existing_user = db.query(User).filter(User.username == create_user_request.username).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken",
            )

        create_user_model = User(
            username=create_user_request.username,
            email=create_user_request.email,
            hashed_password=bcrypt_context.hash(create_user_request.password),
        )
        db.add(create_user_model)
        db.commit()
        db.refresh(create_user_model)

        if create_user_model.email:
            issue_and_send_otp(create_user_model, db)

        return MessageResponse(message="User created successfully")
    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to create user",
        ) from exc


@router.post("/send-otp", response_model=MessageResponse)
async def send_otp(payload: SendOtpRequest, db: db_dependency):
    user = db.query(User).filter(User.username == payload.username).first()
    if not user or not bcrypt_context.verify(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid username or password",
        )
    if not user.email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is not configured for this account",
        )

    issue_and_send_otp(user, db, raise_on_email_error=True)
    return MessageResponse(message="OTP sent to your email")


@router.post("/resend-otp", response_model=MessageResponse)
async def resend_otp(payload: ResendOtpRequest, db: db_dependency):
    user = db.query(User).filter(User.username == payload.username).first()
    if not user:
        return MessageResponse(message="If an account exists, a new code has been sent")
    if not user.email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is not configured for this account",
        )

    issue_and_send_otp(user, db, raise_on_email_error=True)
    return MessageResponse(message="If an account exists, a new code has been sent")


@router.post("/verify-otp", response_model=TokenResponse)
async def verify_otp(payload: VerifyOtpRequest, db: db_dependency):
    user = db.query(User).filter(User.username == payload.username).first()
    if not user or not user.otp_hash:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired code",
        )

    if user.otp_attempts >= MAX_OTP_ATTEMPTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many attempts. Request a new code.",
        )

    if is_otp_expired(user.otp_created_at):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired code",
        )

    if not verify_otp_hash(payload.otp, user.otp_hash):
        user.otp_attempts += 1
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired code",
        )

    user.is_email_verified = True
    user.otp_hash = None
    user.otp_created_at = None
    user.otp_attempts = 0
    db.commit()

    token = create_access_token(user.username, user.id, timedelta(minutes=30))
    return TokenResponse(access_token=token, token_type="bearer")


@router.post("/token", response_model=TokenResponse)
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: db_dependency
):
    try:
        user = authenticate_user(form_data.username, form_data.password, db)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
            )
        token = create_access_token(user.username, user.id, timedelta(minutes=30))
        return TokenResponse(access_token=token, token_type="bearer")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to generate token",
        ) from exc
