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
    generate_invoice_summary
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
