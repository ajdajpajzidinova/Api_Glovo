import uvicorn
from fastapi import FastAPI
from myproject.api import users, review, order, products, store,auth

glovo = FastAPI(title='ApiGlovo')

glovo.include_router(users.user_router)
glovo.include_router(review.review_router)
glovo.include_router(order.courier_router)
glovo.include_router(products.product_router)
glovo.include_router(store.store_router)
glovo.include_router(auth.auth_router)


if __name__ == '__main__':
    uvicorn.run("main:glovo", host='127.0.0.1', port=8000, reload=True)