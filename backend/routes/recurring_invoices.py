from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta
from backend.models import RecurringInvoice, RecurrenceFrequency
from backend.services.schemas import RecurringInvoiceCreate, RecurringInvoiceResponse
from backend.utils.database import get_db
from backend.utils.auth import get_current_user
from backend.models.user import User

router = APIRouter(prefix="/api/recurring-invoices", tags=["Recurring Invoices"])

def calculate_next_invoice_date(start_date: datetime, frequency: RecurrenceFrequency) -> datetime:
    if frequency == RecurrenceFrequency.DAILY:
        return start_date + timedelta(days=1)
    elif frequency == RecurrenceFrequency.WEEKLY:
        return start_date + timedelta(weeks=1)
    elif frequency == RecurrenceFrequency.BIWEEKLY:
        return start_date + timedelta(weeks=2)
    elif frequency == RecurrenceFrequency.MONTHLY:
        return start_date + timedelta(days=30)
    elif frequency == RecurrenceFrequency.QUARTERLY:
        return start_date + timedelta(days=90)
    elif frequency == RecurrenceFrequency.YEARLY:
        return start_date + timedelta(days=365)
    return start_date

@router.get("/", response_model=List[RecurringInvoiceResponse])
def get_recurring_invoices(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(RecurringInvoice)
    
    if active_only:
        query = query.filter(RecurringInvoice.is_active == True)
    
    recurring_invoices = query.offset(skip).limit(limit).all()
    return recurring_invoices

@router.get("/{recurring_invoice_id}", response_model=RecurringInvoiceResponse)
def get_recurring_invoice(
    recurring_invoice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    recurring_invoice = db.query(RecurringInvoice).filter(RecurringInvoice.id == recurring_invoice_id).first()
    if not recurring_invoice:
        raise HTTPException(status_code=404, detail="Recurring invoice not found")
    return recurring_invoice

@router.post("/", response_model=RecurringInvoiceResponse)
def create_recurring_invoice(
    recurring_invoice: RecurringInvoiceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    template_number = f"REC-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    next_invoice_date = calculate_next_invoice_date(recurring_invoice.start_date, recurring_invoice.frequency)
    
    new_recurring_invoice = RecurringInvoice(
        **recurring_invoice.dict(),
        template_number=template_number,
        next_invoice_date=next_invoice_date
    )
    db.add(new_recurring_invoice)
    db.commit()
    db.refresh(new_recurring_invoice)
    return new_recurring_invoice

@router.put("/{recurring_invoice_id}", response_model=RecurringInvoiceResponse)
def update_recurring_invoice(
    recurring_invoice_id: int,
    recurring_invoice: RecurringInvoiceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_recurring_invoice = db.query(RecurringInvoice).filter(RecurringInvoice.id == recurring_invoice_id).first()
    if not db_recurring_invoice:
        raise HTTPException(status_code=404, detail="Recurring invoice not found")
    
    for key, value in recurring_invoice.dict().items():
        setattr(db_recurring_invoice, key, value)
    
    db_recurring_invoice.next_invoice_date = calculate_next_invoice_date(
        db_recurring_invoice.start_date, 
        db_recurring_invoice.frequency
    )
    
    db.commit()
    db.refresh(db_recurring_invoice)
    return db_recurring_invoice

@router.put("/{recurring_invoice_id}/toggle")
def toggle_recurring_invoice(
    recurring_invoice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    recurring_invoice = db.query(RecurringInvoice).filter(RecurringInvoice.id == recurring_invoice_id).first()
    if not recurring_invoice:
        raise HTTPException(status_code=404, detail="Recurring invoice not found")
    
    recurring_invoice.is_active = not recurring_invoice.is_active
    db.commit()
    return {"message": "Recurring invoice status toggled successfully"}

@router.delete("/{recurring_invoice_id}")
def delete_recurring_invoice(
    recurring_invoice_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    recurring_invoice = db.query(RecurringInvoice).filter(RecurringInvoice.id == recurring_invoice_id).first()
    if not recurring_invoice:
        raise HTTPException(status_code=404, detail="Recurring invoice not found")
    
    db.delete(recurring_invoice)
    db.commit()
    return {"message": "Recurring invoice deleted successfully"}
