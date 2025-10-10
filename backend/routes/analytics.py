from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.utils.database import get_db
from backend.utils.auth import get_current_user
from backend.models.user import User
from backend.utils.analytics import (
    get_sales_trend,
    get_expense_trend,
    get_category_breakdown,
    get_top_products_by_revenue,
    get_invoice_status_summary,
    calculate_profit_margin,
    predict_next_month_sales
)
from backend.models.transaction import TransactionType

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])

@router.get("/sales-trend")
def sales_trend(
    months: int = 12,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_sales_trend(db, months)

@router.get("/expense-trend")
def expense_trend(
    months: int = 12,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_expense_trend(db, months)

@router.get("/sales-by-category")
def sales_by_category(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_category_breakdown(db, TransactionType.INCOME)

@router.get("/expenses-by-category")
def expenses_by_category(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_category_breakdown(db, TransactionType.EXPENSE)

@router.get("/top-products")
def top_products(
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_top_products_by_revenue(db, limit)

@router.get("/invoice-summary")
def invoice_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_invoice_status_summary(db)

@router.get("/profit-margin")
def profit_margin(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return {"profit_margin": calculate_profit_margin(db)}

@router.get("/sales-forecast")
def sales_forecast(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return {"predicted_sales": predict_next_month_sales(db)}
