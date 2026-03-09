from sqladmin import ModelView
from myproject.database.models import User, Store, Product, Order, Review, RefreshToken

class UserAdmin(ModelView, model=User):
    column_list = [User.id, User.username, User.email, User.role, User.phone_number]
    column_searchable_list = [User.username, User.email]


class StoreAdmin(ModelView, model=Store):
    column_list = [Store.id, Store.store_name, Store.address, Store.owner_id]


class ProductAdmin(ModelView, model=Product):
    column_list = [Product.id, Product.product_name, Product.price, Product.quantity, Product.store_id]


class OrderAdmin(ModelView, model=Order):
    column_list = [Order.id, Order.client_id, Order.courier_id, Order.status, Order.created_at]


class ReviewAdmin(ModelView, model=Review):
    column_list = [Review.id, Review.user_id, Review.product_id, Review.rating, Review.created_at]


class RefreshTokenAdmin(ModelView, model=RefreshToken):
    column_list = [RefreshToken.id, RefreshToken.user_id, RefreshToken.created_date]
