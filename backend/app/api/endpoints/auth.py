"""Authentication endpoints with email OTP."""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from ...core.config import app_cfg
from ...core.database import get_db
from ...core.email import send_otp_email
from ...core.security import (
    create_access_token,
    generate_otp,
    hash_password,
    verify_password,
)
from ...models.user import OTP, User

router = APIRouter(prefix="/auth", tags=["Authentication"])


# ---- Schemas ----

class RegisterRequest(BaseModel):
    email: EmailStr
    username: str
    password: str
    full_name: str = ""


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class OTPRequest(BaseModel):
    email: EmailStr
    purpose: str = "login"


class OTPVerifyRequest(BaseModel):
    email: EmailStr
    otp: str
    purpose: str = "login"


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    username: str
    is_admin: bool


# ---- Endpoints ----

@router.post("/register", status_code=201)
async def register(req: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == req.email).first():
        raise HTTPException(400, "Email already registered")
    if db.query(User).filter(User.username == req.username).first():
        raise HTTPException(400, "Username already taken")

    user = User(
        email=req.email,
        username=req.username,
        hashed_password=hash_password(req.password),
        full_name=req.full_name,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Send verification OTP
    otp_code = generate_otp()
    otp = OTP(
        email=req.email,
        code=otp_code,
        purpose="register",
        expires_at=datetime.now(timezone.utc)
        + timedelta(minutes=app_cfg().get("otp_expiry_minutes", 5)),
    )
    db.add(otp)
    db.commit()
    await send_otp_email(req.email, otp_code)

    return {"message": "Registration successful. OTP sent to email.", "user_id": user.id}


@router.post("/login")
async def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(401, "Invalid credentials")
    if not user.is_active:
        raise HTTPException(403, "Account is deactivated")

    # Send OTP for 2FA
    otp_code = generate_otp()
    otp = OTP(
        email=req.email,
        code=otp_code,
        purpose="login",
        expires_at=datetime.now(timezone.utc)
        + timedelta(minutes=app_cfg().get("otp_expiry_minutes", 5)),
    )
    db.add(otp)
    db.commit()
    await send_otp_email(req.email, otp_code)

    return {"message": "OTP sent to email. Please verify to complete login."}


@router.post("/verify-otp", response_model=TokenResponse)
async def verify_otp(req: OTPVerifyRequest, db: Session = Depends(get_db)):
    otp = (
        db.query(OTP)
        .filter(
            OTP.email == req.email,
            OTP.code == req.otp,
            OTP.purpose == req.purpose,
            OTP.is_used == False,
        )
        .order_by(OTP.created_at.desc())
        .first()
    )
    if not otp:
        raise HTTPException(400, "Invalid OTP")
    if otp.expires_at < datetime.now(timezone.utc):
        raise HTTPException(400, "OTP has expired")

    otp.is_used = True

    user = db.query(User).filter(User.email == req.email).first()
    if not user:
        raise HTTPException(404, "User not found")

    if req.purpose == "register":
        user.is_verified = True

    db.commit()

    token = create_access_token(data={"sub": str(user.id), "email": user.email})
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        username=user.username,
        is_admin=user.is_admin,
    )


@router.post("/resend-otp")
async def resend_otp(req: OTPRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user:
        raise HTTPException(404, "User not found")

    otp_code = generate_otp()
    otp = OTP(
        email=req.email,
        code=otp_code,
        purpose=req.purpose,
        expires_at=datetime.now(timezone.utc)
        + timedelta(minutes=app_cfg().get("otp_expiry_minutes", 5)),
    )
    db.add(otp)
    db.commit()
    await send_otp_email(req.email, otp_code)

    return {"message": "OTP resent successfully"}
