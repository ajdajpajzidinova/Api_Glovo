from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import List

from myproject.database.models import Product, Store
from myproject.database.schema import ProductOutSchema, ProductInputSchema
from myproject.database.db import SessionLocal

product_router = APIRouter(prefix='/products', tags=["Products"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@product_router.post('/', response_model=ProductOutSchema, status_code=status.HTTP_201_CREATED)
async def create_product(product_data: ProductInputSchema, db: Session = Depends(get_db)):
    store_exists = db.query(Store).filter(Store.id == product_data.store_id).first()
    if not store_exists:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Магазин с id {product_data.store_id} не найден"
        )

    new_product = Product(**product_data.model_dump())
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product

@product_router.get('/', response_model=List[ProductOutSchema])
async def list_products(db: Session = Depends(get_db)):
    return db.query(Product).all()

@product_router.get('/{product_id}/', response_model=ProductOutSchema)
async def detail_product(product_id: int, db: Session = Depends(get_db)):
    product_db = db.query(Product).filter(Product.id == product_id).first()
    if not product_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Товар не найден")
    return product_db

@product_router.put('/{product_id}/', response_model=ProductOutSchema)
async def update_product(product_id: int, product_data: ProductInputSchema, db: Session = Depends(get_db)):
    product_db = db.query(Product).filter(Product.id == product_id).first()
    if not product_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Товар не найден")

    for key, value in product_data.model_dump().items():
        setattr(product_db, key, value)

    db.commit()
    db.refresh(product_db)
    return product_db

@product_router.delete('/{product_id}/', response_model=dict)
async def delete_product(product_id: int, db: Session = Depends(get_db)):
    product_db = db.query(Product).filter(Product.id == product_id).first()
    if not product_db:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Товар не найден")

    db.delete(product_db)
    db.commit()
    return {"message": f"Товар '{product_db.product_name}'  удален"}