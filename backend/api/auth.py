"""Auth API: register, login."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.database import get_db
from backend.models.user import User, UserRole
from backend.schemas.user import UserCreate, UserLogin, Token, UserResponse
from backend.auth import (
    get_password_hash,
    create_access_token,
    hash_user_id,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=Token)
async def register(data: UserCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == data.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")
    user_id = hash_user_id(data.email)
    user = User(
        id=user_id,
        email=data.email,
        hashed_password=get_password_hash(data.password),
        role=UserRole.patient,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    token = create_access_token(data={"sub": user.id, "role": user.role.value})
    return Token(
        access_token=token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            role=user.role,
            preferred_language=user.preferred_language or "en",
            is_active=user.is_active,
        ),
    )


@router.post("/login", response_model=Token)
async def login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    from backend.auth import verify_password
    result = await db.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()
    if not user or not user.hashed_password or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account disabled")
    token = create_access_token(data={"sub": user.id, "role": user.role.value})
    return Token(
        access_token=token,
        user=UserResponse(
            id=user.id,
            email=user.email,
            role=user.role,
            preferred_language=user.preferred_language or "en",
            is_active=user.is_active,
        ),
    )
