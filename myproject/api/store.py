from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import List

from myproject.database.models import Store, User
from myproject.database.schema import StoreOutSchema, StoreInputSchema
from myproject.database.db import SessionLocal

store_router = APIRouter(prefix='/stores', tags=["Stores"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@store_router.post('/', response_model=StoreOutSchema, status_code=status.HTTP_201_CREATED)
async def create_store(store_data: StoreInputSchema, db: Session = Depends(get_db)):
    # Проверяем, существует ли пользователь, который будет владельцем
    owner_exists = db.query(User).filter(User.id == store_data.owner_id).first()
    if not owner_exists:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Пользователь с id {store_data.owner_id} не найден"
        )

    new_store = Store(**store_data.model_dump())
    db.add(new_store)
    db.commit()
    db.refresh(new_store)
    return new_store

@store_router.get('/', response_model=List[StoreOutSchema])
async def list_stores(db: Session = Depends(get_db)):
    # Благодаря relationship в моделях, продукты подтянутся автоматически
    return db.query(Store).all()

@store_router.get('/{store_id}/', response_model=StoreOutSchema)
async def detail_store(store_id: int, db: Session = Depends(get_db)):
    store_db = db.query(Store).filter(Store.id == store_id).first()
    if not store_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Магазин не найден")
    return store_db

@store_router.put('/{store_id}/', response_model=StoreOutSchema)
async def update_store(store_id: int, store_data: StoreInputSchema, db: Session = Depends(get_db)):
    store_db = db.query(Store).filter(Store.id == store_id).first()
    if not store_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Магазин не найден")

    for key, value in store_data.model_dump().items():
        setattr(store_db, key, value)

    db.commit()
    db.refresh(store_db)
    return store_db

@store_router.delete('/{store_id}/', response_model=dict)
async def delete_store(store_id: int, db: Session = Depends(get_db)):
    store_db = db.query(Store).filter(Store.id == store_id).first()
    if not store_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Магазин не найден")

    db.delete(store_db)
    db.commit()
    return {"message": f"Магазин '{store_db.store_name}' успешно удален"}