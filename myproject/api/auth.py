from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import Optional
from passlib.context import CryptContext
from jose import jwt
from datetime import timedelta, datetime, timezone
from myproject.database.db import SessionLocal
from myproject.database.models import User, RefreshToken
from myproject.database.schema import RegisterSchema, LoginSchema
from myproject.config import (
    SECRET_KEY,
    ALGORITHMS,
    ACCESS_TOKEN_LIFETIME,
    REFRESH_TOKEN_LIFETIME
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
auth_router = APIRouter(prefix='/auth', tags=['Auth'])

async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_password_hash(password: str):
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta if expires_delta else timedelta(minutes=ACCESS_TOKEN_LIFETIME)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHMS)

def create_refresh_token(data: dict):
    return create_access_token(data, expires_delta=timedelta(days=REFRESH_TOKEN_LIFETIME))

@auth_router.post('/register/')
async def register(user: RegisterSchema, db: Session = Depends(get_db)):
    user_db = db.query(User).filter(User.username == user.username).first()
    if user_db:
        raise HTTPException(status_code=400, detail='Username уже занят')

    new_user = User(
        username=user.username,
        email=user.email,
        hashed_password=get_password_hash(user.password),
        phone_number=user.phone_number,
        role=user.role
    )
    db.add(new_user)
    db.commit()
    return {"message": "Вы успешно зарегистрировались"}

@auth_router.post('/login/')
async def login(user: LoginSchema, db: Session = Depends(get_db)):
    user_db = db.query(User).filter(User.username == user.username).first()

    if not user_db or not verify_password(user.password, user_db.hashed_password):
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")

    access_token = create_access_token(data={"sub": user_db.username})
    refresh_token = create_refresh_token(data={"sub": user_db.username})

    token_db = RefreshToken(user_id=user_db.id, token=refresh_token)
    db.add(token_db)
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "Bearer"
    }


@auth_router.post('/logout', summary="Выход из системы")
async def logout(refresh_token: str, db: Session = Depends(get_db)):
    stored_token = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()

    if not stored_token:
        raise HTTPException(status_code=401, detail="Токен не найден или уже недействителен")

    db.delete(stored_token)
    db.commit()

    return {"message": "Вы успешно вышли из системы"}


@auth_router.post('/refresh', summary="Обновление access токена")
async def refresh(refresh_token: str, db: Session = Depends(get_db)):
    # Проверяем, есть ли такой refresh токен в базе
    stored_token = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()

    if not stored_token:
        raise HTTPException(status_code=401, detail="Невалидный refresh токен")

    user = stored_token.token_user

    new_access_token = create_access_token(data={"sub": user.username})

    return {
        "access_token": new_access_token,
        "token_type": "Bearer"
    }