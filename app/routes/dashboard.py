from fastapi import APIRouter

from app.services import totals

router = APIRouter(prefix="/dashboard")


@router.get("/totals")
def get_totals():
    return {"total_sales": totals.total_sales()}
