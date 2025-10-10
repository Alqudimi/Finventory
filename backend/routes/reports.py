from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime
from io import BytesIO
import csv
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from backend.models.transaction import Transaction, TransactionType
from backend.models.product import Product
from backend.models.invoice import Invoice
from backend.models.user import User
from backend.utils.database import get_db
from backend.utils.auth import get_current_user

router = APIRouter(prefix="/api/reports", tags=["Reports"])

@router.get("/sales/csv")
def export_sales_csv(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Transaction).filter(Transaction.type == TransactionType.INCOME)
    
    if start_date:
        query = query.filter(Transaction.transaction_date >= start_date)
    if end_date:
        query = query.filter(Transaction.transaction_date <= end_date)
    
    transactions = query.all()
    
    output = BytesIO()
    output.write(b'\xef\xbb\xbf')
    writer = csv.writer(output)
    writer.writerow(['Date', 'Category', 'Description', 'Amount', 'Reference'])
    
    for t in transactions:
        writer.writerow([
            t.transaction_date.strftime('%Y-%m-%d'),
            t.category or '',
            t.description or '',
            t.amount,
            t.reference or ''
        ])
    
    output.seek(0)
    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=sales_report.csv"}
    )

@router.get("/expenses/csv")
def export_expenses_csv(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Transaction).filter(Transaction.type == TransactionType.EXPENSE)
    
    if start_date:
        query = query.filter(Transaction.transaction_date >= start_date)
    if end_date:
        query = query.filter(Transaction.transaction_date <= end_date)
    
    transactions = query.all()
    
    output = BytesIO()
    output.write(b'\xef\xbb\xbf')
    writer = csv.writer(output)
    writer.writerow(['Date', 'Category', 'Description', 'Amount', 'Reference'])
    
    for t in transactions:
        writer.writerow([
            t.transaction_date.strftime('%Y-%m-%d'),
            t.category or '',
            t.description or '',
            t.amount,
            t.reference or ''
        ])
    
    output.seek(0)
    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=expenses_report.csv"}
    )

@router.get("/inventory/csv")
def export_inventory_csv(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    products = db.query(Product).all()
    
    output = BytesIO()
    output.write(b'\xef\xbb\xbf')
    writer = csv.writer(output)
    writer.writerow(['SKU', 'Name', 'Category', 'Quantity', 'Unit Price', 'Cost Price', 'Stock Value'])
    
    for p in products:
        writer.writerow([
            p.sku,
            p.name,
            p.category or '',
            p.quantity,
            p.unit_price,
            p.cost_price,
            p.quantity * p.cost_price
        ])
    
    output.seek(0)
    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=inventory_report.csv"}
    )

@router.get("/profit-loss/pdf")
def export_profit_loss_pdf(
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query_income = db.query(Transaction).filter(Transaction.type == TransactionType.INCOME)
    query_expense = db.query(Transaction).filter(Transaction.type == TransactionType.EXPENSE)
    
    if start_date:
        query_income = query_income.filter(Transaction.transaction_date >= start_date)
        query_expense = query_expense.filter(Transaction.transaction_date >= start_date)
    if end_date:
        query_income = query_income.filter(Transaction.transaction_date <= end_date)
        query_expense = query_expense.filter(Transaction.transaction_date <= end_date)
    
    total_income = query_income.with_entities(func.sum(Transaction.amount)).scalar() or 0
    total_expense = query_expense.with_entities(func.sum(Transaction.amount)).scalar() or 0
    profit = total_income - total_expense
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()
    
    title = Paragraph("Profit & Loss Report", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))
    
    period = f"Period: {start_date.strftime('%Y-%m-%d') if start_date else 'All'} to {end_date.strftime('%Y-%m-%d') if end_date else 'All'}"
    elements.append(Paragraph(period, styles['Normal']))
    elements.append(Spacer(1, 12))
    
    data = [
        ['Description', 'Amount'],
        ['Total Income', f'${total_income:,.2f}'],
        ['Total Expenses', f'${total_expense:,.2f}'],
        ['Net Profit/Loss', f'${profit:,.2f}']
    ]
    
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    elements.append(table)
    doc.build(elements)
    
    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=profit_loss_report.pdf"}
    )
