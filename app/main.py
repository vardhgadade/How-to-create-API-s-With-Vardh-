
from fastapi import  FastAPI

from app.routes.users import router as users_router
from app.routes.products import router as products_router





app=FastAPI()

@app.get("/data")
async def get_data():
    return {"data": "Some important information"}


# @app.get("/")
# def read_root():
#     return {"Hello": "World"}

app.include_router(users_router)
app.include_router(products_router)