from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List

from myproject.database.models import User
from myproject.database.schema import RegisterSchema, UserProfileOutSchema
from myproject.database.db import SessionLocal

user_router = APIRouter(prefix='/users', tags=["Users"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@user_router.post('/', response_model=UserProfileOutSchema)
async def user_create(user: RegisterSchema, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.username == user.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already registered")

    user_db = User(**user.model_dump())
    db.add(user_db)
    db.commit()
    db.refresh(user_db)
    return user_db


@user_router.get('/', response_model=List[UserProfileOutSchema])
async def user_list(db: Session = Depends(get_db)):
    return db.query(User).all()


@user_router.get('/{user_id}/', response_model=UserProfileOutSchema)
async def user_detail(user_id: int, db: Session = Depends(get_db)):
    user_db = db.query(User).filter(User.id == user_id).first()
    if not user_db:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user_db


@user_router.put('/{user_id}/', response_model=dict)
async def user_update(user_id: int, user: RegisterSchema, db: Session = Depends(get_db)):
    user_db = db.query(User).filter(User.id == user_id).first()
    if not user_db:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    for key, value in user.model_dump().items():
        setattr(user_db, key, value)

    db.commit()
    return {"message": "Пользователь обновлен"}


@user_router.delete('/{user_id}/', response_model=dict)
async def user_delete(user_id: int, db: Session = Depends(get_db)):
    user_db = db.query(User).filter(User.id == user_id).first()
    if not user_db:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    db.delete(user_db)
    db.commit()
    return {"message": "Пользователь удален"}