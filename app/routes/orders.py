from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from app.auth import require_token
from app.db import connect
from app.services import totals

router = APIRouter(prefix="/orders", dependencies=[Depends(require_token)])


class Order(BaseModel):
    customer_id: int
    amount: float = Field(gt=0)


@router.post("", status_code=201)
def create_order(body: Order):
    with connect() as conn:
        cur = conn.execute("INSERT INTO orders (customer_id, amount) VALUES (?, ?)", (body.customer_id, body.amount))
    totals.clear_cache()
    return {"id": cur.lastrowid, **body.model_dump()}


@router.put("/{order_id}")
def update_order(order_id: int, body: Order):
    with connect() as conn:
        cur = conn.execute("UPDATE orders SET customer_id = ?, amount = ? WHERE id = ?", (body.customer_id, body.amount, order_id))
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"id": order_id, **body.model_dump()}


@router.get("")
def list_orders(page: int | None = Query(default=None, ge=1), page_size: int | None = Query(default=None, ge=1, le=100)):
    with connect() as conn:
        if page is None and page_size is None:
            rows = conn.execute("SELECT * FROM orders ORDER BY id").fetchall()
        else:
            page = page or 1
            page_size = page_size or 20
            rows = conn.execute("SELECT * FROM orders ORDER BY id LIMIT ? OFFSET ?", (page_size, (page - 1) * page_size)).fetchall()
    return [dict(r) for r in rows]
