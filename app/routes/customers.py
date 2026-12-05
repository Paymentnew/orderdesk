from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from app.auth import require_token
from app.db import connect

router = APIRouter(prefix="/customers", dependencies=[Depends(require_token)])


class Customer(BaseModel):
    name: str
    email: str


@router.post("", status_code=201)
def create_customer(body: Customer):
    with connect() as conn:
        cur = conn.execute("INSERT INTO customers (name, email) VALUES (?, ?)", (body.name, body.email))
    return {"id": cur.lastrowid, **body.model_dump()}


@router.get("")
def list_customers(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100)):
    with connect() as conn:
        rows = conn.execute("SELECT * FROM customers ORDER BY id LIMIT ? OFFSET ?", (page_size, (page - 1) * page_size)).fetchall()
    return {"page": page, "page_size": page_size, "items": [dict(r) for r in rows]}
