from .views import (
    UserAdmin,
    StoreAdmin,
    ProductAdmin,
    OrderAdmin,
    ReviewAdmin,
    RefreshTokenAdmin
)
from fastapi import FastAPI
from sqladmin import Admin
from myproject.database.db import engine


def setup_admin(store_app: FastAPI):
    admin = Admin(store_app, engine)
    admin.add_view(UserAdmin)
    admin.add_view(StoreAdmin)
    admin.add_view(ProductAdmin)
    admin.add_view(OrderAdmin)
    admin.add_view(ReviewAdmin)
    admin.add_view(RefreshTokenAdmin)