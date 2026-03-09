from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import List

from myproject.database.models import Review, Product, User
from myproject.database.schema import ReviewOutSchema, ReviewInputSchema
from myproject.database.db import SessionLocal

review_router = APIRouter(prefix='/reviews', tags=["Reviews"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@review_router.post('/', response_model=ReviewOutSchema, status_code=status.HTTP_201_CREATED)
async def create_review(review_data: ReviewInputSchema, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == review_data.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Товар не найден")

    new_review = Review(
        **review_data.model_dump(),
        user_id=1
    )

    db.add(new_review)
    db.commit()
    db.refresh(new_review)
    return new_review


@review_router.get('/product/{product_id}/', response_model=List[ReviewOutSchema])
async def get_product_reviews(product_id: int, db: Session = Depends(get_db)):
    return db.query(Review).filter(Review.product_id == product_id).all()


@review_router.delete('/{review_id}/', response_model=dict)
async def delete_review(review_id: int, db: Session = Depends(get_db)):
    review_db = db.query(Review).filter(Review.id == review_id).first()
    if not review_db:
        raise HTTPException(status_code=404, detail="Отзыв не найден")

    db.delete(review_db)
    db.commit()
    return {"message": "Отзыв удален"}