from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from backend.models import Transaction, TransactionType, Product, Invoice, InvoiceStatus
from datetime import datetime, timedelta
from typing import Dict, List, Any
import calendar

def get_sales_trend(db: Session, months: int = 12) -> List[Dict[str, Any]]:
    end_date = datetime.now()
    start_date = end_date - timedelta(days=months * 30)
    
    results = db.query(
        extract('year', Transaction.transaction_date).label('year'),
        extract('month', Transaction.transaction_date).label('month'),
        func.sum(Transaction.amount).label('total')
    ).filter(
        Transaction.type == TransactionType.INCOME,
        Transaction.transaction_date >= start_date
    ).group_by('year', 'month').order_by('year', 'month').all()
    
    trend_data = []
    for row in results:
        month_name = calendar.month_abbr[int(row.month)]
        trend_data.append({
            'period': f"{month_name} {int(row.year)}",
            'sales': float(row.total or 0)
        })
    
    return trend_data

def get_expense_trend(db: Session, months: int = 12) -> List[Dict[str, Any]]:
    end_date = datetime.now()
    start_date = end_date - timedelta(days=months * 30)
    
    results = db.query(
        extract('year', Transaction.transaction_date).label('year'),
        extract('month', Transaction.transaction_date).label('month'),
        func.sum(Transaction.amount).label('total')
    ).filter(
        Transaction.type == TransactionType.EXPENSE,
        Transaction.transaction_date >= start_date
    ).group_by('year', 'month').order_by('year', 'month').all()
    
    trend_data = []
    for row in results:
        month_name = calendar.month_abbr[int(row.month)]
        trend_data.append({
            'period': f"{month_name} {int(row.year)}",
            'expenses': float(row.total or 0)
        })
    
    return trend_data

def get_category_breakdown(db: Session, transaction_type: TransactionType) -> List[Dict[str, Any]]:
    results = db.query(
        Transaction.category,
        func.sum(Transaction.amount).label('total')
    ).filter(
        Transaction.type == transaction_type,
        Transaction.category.isnot(None)
    ).group_by(Transaction.category).all()
    
    return [
        {'category': row.category, 'amount': float(row.total or 0)}
        for row in results
    ]

def get_top_products_by_revenue(db: Session, limit: int = 10) -> List[Dict[str, Any]]:
    products = db.query(Product).all()
    product_revenue = []
    
    for product in products:
        revenue = (product.unit_price * product.quantity)
        product_revenue.append({
            'id': product.id,
            'name': product.name,
            'revenue': revenue,
            'quantity': product.quantity
        })
    
    product_revenue.sort(key=lambda x: x['revenue'], reverse=True)
    return product_revenue[:limit]

def get_invoice_status_summary(db: Session) -> Dict[str, int]:
    draft_count = db.query(Invoice).filter(Invoice.status == InvoiceStatus.DRAFT).count()
    sent_count = db.query(Invoice).filter(Invoice.status == InvoiceStatus.SENT).count()
    paid_count = db.query(Invoice).filter(Invoice.status == InvoiceStatus.PAID).count()
    cancelled_count = db.query(Invoice).filter(Invoice.status == InvoiceStatus.CANCELLED).count()
    
    return {
        'draft': draft_count,
        'sent': sent_count,
        'paid': paid_count,
        'cancelled': cancelled_count
    }

def calculate_profit_margin(db: Session) -> float:
    total_sales = db.query(func.sum(Transaction.amount)).filter(
        Transaction.type == TransactionType.INCOME
    ).scalar() or 0
    
    total_expenses = db.query(func.sum(Transaction.amount)).filter(
        Transaction.type == TransactionType.EXPENSE
    ).scalar() or 0
    
    if total_sales == 0:
        return 0.0
    
    profit_margin = ((total_sales - total_expenses) / total_sales) * 100
    return round(profit_margin, 2)

def predict_next_month_sales(db: Session) -> float:
    trends = get_sales_trend(db, months=6)
    
    if len(trends) < 2:
        return 0.0
    
    recent_sales = [t['sales'] for t in trends[-3:]]
    avg_sales = sum(recent_sales) / len(recent_sales)
    
    growth_rate = 1.05
    predicted = avg_sales * growth_rate
    
    return round(predicted, 2)
