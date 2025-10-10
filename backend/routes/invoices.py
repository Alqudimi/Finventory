from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from backend.models.invoice import Invoice, InvoiceItem, InvoiceStatus
from backend.models.product import Product
from backend.models.user import User
from backend.services.schemas import InvoiceCreate, InvoiceResponse
from backend.utils.database import get_db
from backend.utils.auth import get_current_user

router = APIRouter(prefix="/api/invoices", tags=["Invoices"])

def generate_invoice_number(db: Session) -> str:
    last_invoice = db.query(Invoice).order_by(Invoice.id.desc()).first()
    if last_invoice:
        last_num = int(last_invoice.invoice_number.split("-")[1])
        return f"INV-{last_num + 1:06d}"
    return "INV-000001"

@router.get("/", response_model=List[InvoiceResponse])
def get_invoices(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    invoices = db.query(Invoice).order_by(Invoice.created_at.desc()).offset(skip).limit(limit).all()
    return invoices

@router.get("/{invoice_id}", response_model=InvoiceResponse)
def get_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice

@router.post("/", response_model=InvoiceResponse)
def create_invoice(
    invoice: InvoiceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    invoice_number = generate_invoice_number(db)
    
    subtotal = sum(item.quantity * item.unit_price for item in invoice.items)
    total = subtotal + invoice.tax - invoice.discount
    
    new_invoice = Invoice(
        invoice_number=invoice_number,
        customer_id=invoice.customer_id,
        status=InvoiceStatus.DRAFT,
        subtotal=subtotal,
        tax=invoice.tax,
        discount=invoice.discount,
        total=total,
        notes=invoice.notes,
        invoice_date=invoice.invoice_date,
        due_date=invoice.due_date
    )
    db.add(new_invoice)
    db.flush()
    
    for item in invoice.items:
        invoice_item = InvoiceItem(
            invoice_id=new_invoice.id,
            product_id=item.product_id,
            description=item.description,
            quantity=item.quantity,
            unit_price=item.unit_price,
            total=item.quantity * item.unit_price
        )
        db.add(invoice_item)
        
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if product:
            product.quantity -= item.quantity
    
    db.commit()
    db.refresh(new_invoice)
    return new_invoice

@router.put("/{invoice_id}/status", response_model=InvoiceResponse)
def update_invoice_status(
    invoice_id: int,
    status: InvoiceStatus,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    invoice.status = status
    db.commit()
    db.refresh(invoice)
    return invoice

@router.delete("/{invoice_id}")
def delete_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    for item in invoice.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if product:
            product.quantity += item.quantity
    
    db.delete(invoice)
    db.commit()
    return {"message": "Invoice deleted successfully"}
