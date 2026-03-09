from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from decimal import Decimal
from datetime import datetime
from .models import UserRole  

class RegisterSchema(BaseModel):
    username: str
    email: EmailStr
    password: str = Field(..., min_length=8)
    phone_number: Optional[str] = None
    role: UserRole = UserRole.CLIENT


class LoginSchema(BaseModel):
    username: str
    password: str


class UserProfileOutSchema(BaseModel):
    id: int
    username: str
    email: EmailStr
    phone_number: Optional[str]
    role: UserRole

    class Config:
        from_attributes = True



class ProductInputSchema(BaseModel):
    product_name: str
    price: Decimal = Field(max_digits=10, decimal_places=2)
    quantity: int = Field(default=0, ge=0)
    store_id: int


class ProductOutSchema(BaseModel):
    id: int
    product_name: str
    price: Decimal
    quantity: int
    store_id: int

    class Config:
        from_attributes = True



class StoreInputSchema(BaseModel):
    store_name: str
    description: Optional[str] = None
    address: str
    owner_id: int


class StoreOutSchema(BaseModel):
    id: int
    store_name: str
    description: Optional[str]
    address: str
    owner_id: int
    products: List[ProductOutSchema] = []

    class Config:
        from_attributes = True

class OrderAssignCourierSchema(BaseModel):
    order_id: int
    courier_id: int

class CourierShortInfoSchema(BaseModel):
    id: int
    username: str
    phone_number: Optional[str]

    class Config:
        from_attributes = True

class OrderOutSchema(BaseModel):
    id: int
    client_id: int
    courier_id: Optional[int] = None
    courier: Optional[CourierShortInfoSchema] = None # Теперь видим, кто везет
    delivery_address: str
    status: str
    created_at: datetime
    products: List[ProductOutSchema]

    class Config:
        from_attributes = True

class ReviewInputSchema(BaseModel):
    product_id: int
    rating: int = Field
    comment: Optional[str]

class ReviewOutSchema(BaseModel):
    id: int
    product_id: int
    user_id: int
    rating: int
    comment: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True