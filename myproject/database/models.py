from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from sqlalchemy import ForeignKey, String, Text, Table, Column, Enum,func,Integer,DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship, DeclarativeBase
import enum
from sqlalchemy import Numeric

class Base(DeclarativeBase):
    pass


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    OWNER = "owner"
    CLIENT = "client"
    COURIER = "courier"


order_products = Table(
    "order_products",
    Base.metadata,
    Column("order_id", ForeignKey("orders.id"), primary_key=True),
    Column("product_id", ForeignKey("products.id"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(100), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    phone_number: Mapped[Optional[str]] = mapped_column(String(20))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), default=UserRole.CLIENT)


    user_token: Mapped[List["RefreshToken"]] = relationship(back_populates="token_user")

    owned_stores: Mapped[List["Store"]] = relationship(back_populates="owner")
    client_orders: Mapped[List["Order"]] = relationship(
        foreign_keys="[Order.client_id]", back_populates="client"
    )
    courier_orders: Mapped[List["Order"]] = relationship(
        foreign_keys="[Order.courier_id]", back_populates="courier")


class Store(Base):
    __tablename__ = "stores"

    id: Mapped[int] = mapped_column(primary_key=True)
    store_name: Mapped[str] = mapped_column(String(255))
    description: Mapped[Optional[str]] = mapped_column(Text)
    address: Mapped[str] = mapped_column(String(255))
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    owner: Mapped["User"] = relationship(back_populates="owned_stores")
    products: Mapped[List["Product"]] = relationship(back_populates="store")

class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_name: Mapped[str] = mapped_column(String(255))
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    quantity: Mapped[int] = mapped_column(default=0)
    store_id: Mapped[int] = mapped_column(ForeignKey("stores.id"))


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    courier_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)

    delivery_address: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(50), default="pending")  # Добавим статус
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    products: Mapped[List["Product"]] = relationship(secondary=order_products)
    client: Mapped["User"] = relationship(foreign_keys=[client_id], back_populates="client_orders")

    courier: Mapped[Optional["User"]] = relationship(foreign_keys=[courier_id], back_populates="courier_orders")


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    rating: Mapped[int] = mapped_column(default=5)
    comment: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"))

    user: Mapped["User"] = relationship()
    product: Mapped["Product"] = relationship()


class RefreshToken(Base):
    __tablename__ = 'refresh_token'

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    token_user: Mapped['User'] = relationship('User', back_populates='user_token')

    token: Mapped[str] = mapped_column(String)
    created_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)