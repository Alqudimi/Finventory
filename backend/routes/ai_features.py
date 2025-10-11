from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional, Dict
from backend.utils.database import get_db
from backend.utils.auth import get_current_user
from backend.models import User, Transaction, Product, Invoice, Customer
from backend.utils.ai_helper import (
    categorize_transaction,
    generate_product_description,
    generate_financial_insights,
    chat_with_ai_assistant,
    generate_invoice_summary,
    forecast_product_demand,
    detect_transaction_fraud,
    forecast_cash_flow,
    generate_smart_alerts
)
from sqlalchemy import func, case
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/ai", tags=["AI Features"])


class TransactionCategorizationRequest(BaseModel):
    description: str
    amount: float
    transaction_type: str


class TransactionCategorizationResponse(BaseModel):
    category: str
    confidence: float
    reasoning: str


class ProductDescriptionRequest(BaseModel):
    product_name: str
    category: str
    price: float
    existing_description: Optional[str] = None


class ProductDescriptionResponse(BaseModel):
    description: str
    features: List[str]
    selling_points: List[str]


class FinancialInsightResponse(BaseModel):
    insights: List[str]
    recommendations: List[str]
    risk_factors: List[str]
    opportunities: List[str]


class ChatRequest(BaseModel):
    message: str
    include_context: bool = True


class ChatResponse(BaseModel):
    response: str


class InvoiceSummaryResponse(BaseModel):
    summary: str


@router.post("/categorize-transaction", response_model=TransactionCategorizationResponse)
def ai_categorize_transaction(
    request: TransactionCategorizationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Use AI to automatically categorize a transaction."""
    try:
        result = categorize_transaction(
            description=request.description,
            amount=request.amount,
            transaction_type=request.transaction_type
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI categorization failed: {str(e)}")


@router.post("/generate-product-description", response_model=ProductDescriptionResponse)
def ai_generate_product_description(
    request: ProductDescriptionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate AI-powered product descriptions."""
    try:
        result = generate_product_description(
            product_name=request.product_name,
            category=request.category,
            price=request.price,
            existing_description=request.existing_description
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Description generation failed: {str(e)}")


@router.get("/financial-insights", response_model=FinancialInsightResponse)
def ai_financial_insights(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate AI-powered financial insights and recommendations."""
    try:
        # Gather financial data
        total_revenue = db.query(func.sum(Transaction.amount)).filter(
            Transaction.type == "income"
        ).scalar() or 0

        total_expenses = db.query(func.sum(Transaction.amount)).filter(
            Transaction.type == "expense"
        ).scalar() or 0

        net_profit = total_revenue - total_expenses
        profit_margin = (net_profit / total_revenue * 100) if total_revenue > 0 else 0

        # Get top revenue categories
        top_categories = db.query(
            Transaction.category,
            func.sum(Transaction.amount).label('total')
        ).filter(
            Transaction.type == "income"
        ).group_by(
            Transaction.category
        ).order_by(
            func.sum(Transaction.amount).desc()
        ).limit(5).all()

        top_category_names = [cat[0] for cat in top_categories if cat[0]]

        # Get outstanding invoices
        outstanding_invoices = db.query(func.sum(Invoice.total)).filter(
            Invoice.status != "paid"
        ).scalar() or 0

        # Get inventory value
        inventory_value = db.query(
            func.sum(Product.quantity * Product.cost_price)
        ).scalar() or 0

        # Determine trend (simple comparison of last 2 months)
        thirty_days_ago = datetime.now() - timedelta(days=30)
        sixty_days_ago = datetime.now() - timedelta(days=60)

        recent_revenue = db.query(func.sum(Transaction.amount)).filter(
            Transaction.type == "income",
            Transaction.transaction_date >= thirty_days_ago
        ).scalar() or 0

        previous_revenue = db.query(func.sum(Transaction.amount)).filter(
            Transaction.type == "income",
            Transaction.transaction_date >= sixty_days_ago,
            Transaction.transaction_date < thirty_days_ago
        ).scalar() or 0

        if recent_revenue > previous_revenue * 1.1:
            trend = "growing"
        elif recent_revenue < previous_revenue * 0.9:
            trend = "declining"
        else:
            trend = "stable"

        financial_data = {
            "total_revenue": float(total_revenue),
            "total_expenses": float(total_expenses),
            "net_profit": float(net_profit),
            "profit_margin": float(profit_margin),
            "top_categories": top_category_names,
            "trend": trend,
            "outstanding_invoices": float(outstanding_invoices),
            "inventory_value": float(inventory_value)
        }

        result = generate_financial_insights(financial_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Insights generation failed: {str(e)}")


@router.post("/chat", response_model=ChatResponse)
def ai_chat_assistant(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """AI-powered business assistant for answering queries."""
    try:
        business_context = None
        
        if request.include_context:
            # Provide business context to AI
            total_customers = db.query(func.count(Customer.id)).scalar()
            total_products = db.query(func.count(Product.id)).scalar()
            total_invoices = db.query(func.count(Invoice.id)).scalar()
            
            low_stock_count = db.query(func.count(Product.id)).filter(
                Product.quantity <= Product.reorder_level
            ).scalar()

            business_context = {
                "total_customers": total_customers,
                "total_products": total_products,
                "total_invoices": total_invoices,
                "low_stock_products": low_stock_count,
                "user_role": current_user.role
            }

        response = chat_with_ai_assistant(request.message, business_context)
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat assistant failed: {str(e)}")


@router.get("/invoice/{invoice_id}/summary", response_model=InvoiceSummaryResponse)
def ai_invoice_summary(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate AI-powered invoice summary."""
    try:
        invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
        if not invoice:
            raise HTTPException(status_code=404, detail="Invoice not found")

        customer = db.query(Customer).filter(Customer.id == invoice.customer_id).first()

        invoice_data = {
            "invoice_number": invoice.invoice_number,
            "customer_name": customer.name if customer else "Unknown",
            "total": invoice.total,
            "status": invoice.status,
            "items": invoice.items,
            "due_date": str(invoice.due_date)
        }

        summary = generate_invoice_summary(invoice_data)
        return {"summary": summary}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summary generation failed: {str(e)}")


class DemandForecastResponse(BaseModel):
    product_name: str
    predicted_demand: int
    confidence: float
    reasoning: str
    recommended_reorder_quantity: int
    trend: str


class FraudAnalysisResponse(BaseModel):
    is_suspicious: bool
    risk_score: float
    reasons: List[str]
    recommendations: List[str]


class CashFlowForecastResponse(BaseModel):
    next_30_days: float
    next_60_days: float
    next_90_days: float
    trend: str
    insights: List[str]
    warnings: List[str]


class SmartAlertResponse(BaseModel):
    alert_type: str
    priority: str
    message: str
    action_items: List[str]


@router.get("/demand-forecast/{product_id}", response_model=DemandForecastResponse)
def ai_demand_forecast(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """AI-powered inventory demand forecasting for a specific product."""
    try:
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")

        # Get sales history from invoices
        sales_history = []
        invoices = db.query(Invoice).filter(
            Invoice.status == "paid"
        ).order_by(Invoice.invoice_date.desc()).limit(50).all()
        
        for invoice in invoices:
            if invoice.items:
                for item in invoice.items:
                    if item.get('product_id') == product_id:
                        sales_history.append({
                            'date': str(invoice.invoice_date),
                            'quantity': item.get('quantity', 0),
                            'revenue': item.get('quantity', 0) * item.get('price', 0)
                        })

        # Calculate average monthly sales
        if sales_history:
            total_quantity = sum(sale['quantity'] for sale in sales_history)
            months_of_data = max(1, len(sales_history) / 4)  # Rough estimate
            avg_monthly_sales = total_quantity / months_of_data
        else:
            avg_monthly_sales = 0

        product_data = {
            'name': product.name,
            'category': product.category,
            'current_stock': product.quantity,
            'reorder_level': product.reorder_level,
            'avg_monthly_sales': avg_monthly_sales
        }

        result = forecast_product_demand(product_data, sales_history)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Demand forecasting failed: {str(e)}")


@router.post("/fraud-detection", response_model=FraudAnalysisResponse)
def ai_fraud_detection(
    transaction_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """AI-powered fraud detection for a transaction."""
    try:
        transaction = db.query(Transaction).filter(Transaction.id == transaction_id).first()
        if not transaction:
            raise HTTPException(status_code=404, detail="Transaction not found")

        # Get user's transaction history
        user_history = db.query(Transaction).filter(
            Transaction.id != transaction_id
        ).order_by(Transaction.transaction_date.desc()).limit(20).all()

        history_data = [
            {
                'date': str(t.transaction_date),
                'amount': float(t.amount),
                'type': t.type,
                'category': t.category
            }
            for t in user_history
        ]

        # Calculate average transaction amount
        avg_amount = db.query(func.avg(Transaction.amount)).scalar() or 0

        # Get typical categories
        typical_categories = db.query(
            Transaction.category
        ).group_by(Transaction.category).order_by(
            func.count(Transaction.id).desc()
        ).limit(5).all()
        
        typical_category_names = [cat[0] for cat in typical_categories if cat[0]]

        transaction_data = {
            'amount': float(transaction.amount),
            'type': transaction.type,
            'description': transaction.description,
            'category': transaction.category,
            'date': str(transaction.transaction_date),
            'avg_amount': float(avg_amount),
            'typical_categories': typical_category_names
        }

        result = detect_transaction_fraud(transaction_data, history_data)
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Fraud detection failed: {str(e)}")


@router.get("/cash-flow-forecast", response_model=CashFlowForecastResponse)
def ai_cash_flow_forecast(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """AI-powered cash flow forecasting for next 30, 60, and 90 days."""
    try:
        # Calculate current balance from transactions
        total_revenue = db.query(func.sum(Transaction.amount)).filter(
            Transaction.type == "income"
        ).scalar() or 0

        total_expenses = db.query(func.sum(Transaction.amount)).filter(
            Transaction.type == "expense"
        ).scalar() or 0

        current_balance = total_revenue - total_expenses

        # Get average monthly revenue and expenses
        thirty_days_ago = datetime.now() - timedelta(days=30)
        sixty_days_ago = datetime.now() - timedelta(days=60)

        recent_revenue = db.query(func.sum(Transaction.amount)).filter(
            Transaction.type == "income",
            Transaction.transaction_date >= thirty_days_ago
        ).scalar() or 0

        recent_expenses = db.query(func.sum(Transaction.amount)).filter(
            Transaction.type == "expense",
            Transaction.transaction_date >= thirty_days_ago
        ).scalar() or 0

        # Get outstanding invoices
        outstanding_invoices = db.query(func.sum(Invoice.total)).filter(
            Invoice.status != "paid"
        ).scalar() or 0

        # Determine trends
        previous_revenue = db.query(func.sum(Transaction.amount)).filter(
            Transaction.type == "income",
            Transaction.transaction_date >= sixty_days_ago,
            Transaction.transaction_date < thirty_days_ago
        ).scalar() or 0

        previous_expenses = db.query(func.sum(Transaction.amount)).filter(
            Transaction.type == "expense",
            Transaction.transaction_date >= sixty_days_ago,
            Transaction.transaction_date < thirty_days_ago
        ).scalar() or 0

        revenue_trend = "growing" if recent_revenue > previous_revenue * 1.1 else "declining" if recent_revenue < previous_revenue * 0.9 else "stable"
        expense_trend = "growing" if recent_expenses > previous_expenses * 1.1 else "declining" if recent_expenses < previous_expenses * 0.9 else "stable"

        # Build monthly summary
        monthly_summary = f"Last 30 days: Revenue ${recent_revenue:.2f}, Expenses ${recent_expenses:.2f}, Net ${recent_revenue - recent_expenses:.2f}"

        financial_data = {
            'current_balance': float(current_balance),
            'avg_monthly_revenue': float(recent_revenue),
            'avg_monthly_expenses': float(recent_expenses),
            'outstanding_invoices': float(outstanding_invoices),
            'upcoming_bills': 0.0,  # Can be enhanced with bill tracking
            'revenue_trend': revenue_trend,
            'expense_trend': expense_trend,
            'monthly_summary': monthly_summary
        }

        result = forecast_cash_flow(financial_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Cash flow forecasting failed: {str(e)}")


@router.get("/smart-alerts", response_model=List[SmartAlertResponse])
def ai_smart_alerts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate AI-powered smart alerts based on business patterns."""
    try:
        # Gather business metrics
        thirty_days_ago = datetime.now() - timedelta(days=30)
        
        monthly_revenue = db.query(func.sum(Transaction.amount)).filter(
            Transaction.type == "income",
            Transaction.transaction_date >= thirty_days_ago
        ).scalar() or 0

        monthly_expenses = db.query(func.sum(Transaction.amount)).filter(
            Transaction.type == "expense",
            Transaction.transaction_date >= thirty_days_ago
        ).scalar() or 0

        profit_margin = ((monthly_revenue - monthly_expenses) / monthly_revenue * 100) if monthly_revenue > 0 else 0

        low_stock_count = db.query(func.count(Product.id)).filter(
            Product.quantity <= Product.reorder_level
        ).scalar() or 0

        overdue_invoices = db.query(Invoice).filter(
            Invoice.status != "paid",
            Invoice.due_date < datetime.now()
        ).all()

        overdue_count = len(overdue_invoices)
        overdue_amount = sum(inv.total for inv in overdue_invoices)

        # Determine cash flow status
        if monthly_revenue - monthly_expenses > monthly_revenue * 0.2:
            cash_flow_status = "excellent"
        elif monthly_revenue - monthly_expenses > 0:
            cash_flow_status = "positive"
        elif monthly_revenue - monthly_expenses > -monthly_revenue * 0.1:
            cash_flow_status = "concerning"
        else:
            cash_flow_status = "critical"

        # Calculate growth rate
        sixty_days_ago = datetime.now() - timedelta(days=60)
        previous_revenue = db.query(func.sum(Transaction.amount)).filter(
            Transaction.type == "income",
            Transaction.transaction_date >= sixty_days_ago,
            Transaction.transaction_date < thirty_days_ago
        ).scalar() or 0

        growth_rate = ((monthly_revenue - previous_revenue) / previous_revenue * 100) if previous_revenue > 0 else 0

        business_data = {
            'monthly_revenue': float(monthly_revenue),
            'monthly_expenses': float(monthly_expenses),
            'profit_margin': float(profit_margin),
            'low_stock_count': low_stock_count,
            'overdue_invoices_count': overdue_count,
            'overdue_amount': float(overdue_amount),
            'cash_flow_status': cash_flow_status,
            'anomalies': f"{overdue_count} overdue invoices, {low_stock_count} low stock items" if (overdue_count > 0 or low_stock_count > 0) else "None detected",
            'growth_rate': float(growth_rate),
            'trend_summary': f"Revenue {'increased' if growth_rate > 0 else 'decreased'} by {abs(growth_rate):.1f}% vs previous month"
        }

        alerts = generate_smart_alerts(business_data)
        return alerts
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Smart alerts generation failed: {str(e)}")
