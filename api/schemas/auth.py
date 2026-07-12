from pydantic import BaseModel, EmailStr


class UserCreateRequest(BaseModel):
    username: str
    password: str
    email: EmailStr | None = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    username: str
    password: str


class SendOtpRequest(BaseModel):
    username: str
    password: str


class VerifyOtpRequest(BaseModel):
    username: str
    otp: str


class ResendOtpRequest(BaseModel):
    username: str
