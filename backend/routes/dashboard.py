from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.models.transaction import Transaction, TransactionType
from backend.models.product import Product
from backend.models.customer import Customer
from backend.models.supplier import Supplier
from backend.models.invoice import Invoice, InvoiceStatus
from backend.models.user import User
from backend.services.schemas import DashboardMetrics
from backend.utils.database import get_db
from backend.utils.auth import get_current_user

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])

@router.get("/metrics", response_model=DashboardMetrics)
def get_dashboard_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    total_sales = db.query(func.sum(Transaction.amount)).filter(
        Transaction.type == TransactionType.INCOME
    ).scalar() or 0
    
    total_expenses = db.query(func.sum(Transaction.amount)).filter(
        Transaction.type == TransactionType.EXPENSE
    ).scalar() or 0
    
    total_profit = total_sales - total_expenses
    
    products = db.query(Product).all()
    stock_value = sum(p.quantity * p.cost_price for p in products)
    
    low_stock_count = db.query(Product).filter(
        Product.quantity <= Product.reorder_level
    ).count()
    
    total_customers = db.query(Customer).count()
    total_suppliers = db.query(Supplier).count()
    
    pending_invoices = db.query(Invoice).filter(
        Invoice.status.in_([InvoiceStatus.DRAFT, InvoiceStatus.SENT])
    ).count()
    
    recent_transactions = db.query(Transaction).order_by(
        Transaction.transaction_date.desc()
    ).limit(10).all()
    
    top_products = db.query(Product).order_by(
        (Product.quantity * Product.unit_price).desc()
    ).limit(5).all()
    
    return DashboardMetrics(
        total_sales=total_sales,
        total_expenses=total_expenses,
        total_profit=total_profit,
        stock_value=stock_value,
        low_stock_count=low_stock_count,
        total_customers=total_customers,
        total_suppliers=total_suppliers,
        pending_invoices=pending_invoices,
        recent_transactions=recent_transactions,
        top_products=top_products
    )
