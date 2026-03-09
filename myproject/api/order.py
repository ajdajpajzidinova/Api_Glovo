from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import List

from myproject.database.models import Order, User, UserRole
from myproject.database.schema import OrderOutSchema
from myproject.database.db import SessionLocal

courier_router = APIRouter(prefix='/courier', tags=["Courier Operations"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@courier_router.get('/available-orders', response_model=List[OrderOutSchema])
async def list_available_orders(db: Session = Depends(get_db)):
    orders = db.query(Order).filter(Order.courier_id == None).all()
    return orders


@courier_router.post('/take-order/{order_id}', response_model=OrderOutSchema)
async def take_order(order_id: int, courier_id: int, db: Session = Depends(get_db)):
    courier = db.query(User).filter(User.id == courier_id, User.role == UserRole.COURIER).first()
    if not courier:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Пользователь не найден или не является курьером"
        )

    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Заказ не найден")

    if order.courier_id is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Заказ уже занят другим курьером")

    order.courier_id = courier_id
    db.commit()
    db.refresh(order)
    return order


@courier_router.get('/my-orders/{courier_id}', response_model=List[OrderOutSchema])
async def my_orders(courier_id: int, db: Session = Depends(get_db)):
    return db.query(Order).filter(Order.courier_id == courier_id).all()


@courier_router.patch('/complete-order/{order_id}', response_model=dict)
async def complete_order(order_id: int, courier_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id, Order.courier_id == courier_id).first()

    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Заказ не найден или вы не являетесь его исполнителем")

    db.commit()
    return {"message": f"Заказ #{order_id} успешно доставлен"}