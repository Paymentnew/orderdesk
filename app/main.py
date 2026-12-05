from fastapi import FastAPI

from app.db import init_db
from app.routes import customers, dashboard, orders

init_db()
app = FastAPI(title="OrderDesk")
app.include_router(customers.router)
app.include_router(orders.router)
app.include_router(dashboard.router)
