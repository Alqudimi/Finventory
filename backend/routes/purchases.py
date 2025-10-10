from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from backend.models.purchase import Purchase, PurchaseItem, PurchaseStatus
from backend.models.product import Product
from backend.models.user import User
from backend.services.schemas import PurchaseCreate, PurchaseResponse
from backend.utils.database import get_db
from backend.utils.auth import get_current_user

router = APIRouter(prefix="/api/purchases", tags=["Purchases"])

def generate_purchase_number(db: Session) -> str:
    last_purchase = db.query(Purchase).order_by(Purchase.id.desc()).first()
    if last_purchase:
        last_num = int(last_purchase.purchase_number.split("-")[1])
        return f"PUR-{last_num + 1:06d}"
    return "PUR-000001"

@router.get("/", response_model=List[PurchaseResponse])
def get_purchases(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    purchases = db.query(Purchase).order_by(Purchase.created_at.desc()).offset(skip).limit(limit).all()
    return purchases

@router.get("/{purchase_id}", response_model=PurchaseResponse)
def get_purchase(
    purchase_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    purchase = db.query(Purchase).filter(Purchase.id == purchase_id).first()
    if not purchase:
        raise HTTPException(status_code=404, detail="Purchase not found")
    return purchase

@router.post("/", response_model=PurchaseResponse)
def create_purchase(
    purchase: PurchaseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    purchase_number = generate_purchase_number(db)
    
    subtotal = sum(item.quantity * item.unit_price for item in purchase.items)
    total = subtotal + purchase.tax
    
    new_purchase = Purchase(
        purchase_number=purchase_number,
        supplier_id=purchase.supplier_id,
        status=PurchaseStatus.PENDING,
        subtotal=subtotal,
        tax=purchase.tax,
        total=total,
        notes=purchase.notes,
        purchase_date=purchase.purchase_date
    )
    db.add(new_purchase)
    db.flush()
    
    for item in purchase.items:
        purchase_item = PurchaseItem(
            purchase_id=new_purchase.id,
            product_id=item.product_id,
            description=item.description,
            quantity=item.quantity,
            unit_price=item.unit_price,
            total=item.quantity * item.unit_price
        )
        db.add(purchase_item)
    
    db.commit()
    db.refresh(new_purchase)
    return new_purchase

@router.put("/{purchase_id}/status", response_model=PurchaseResponse)
def update_purchase_status(
    purchase_id: int,
    status: PurchaseStatus,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    purchase = db.query(Purchase).filter(Purchase.id == purchase_id).first()
    if not purchase:
        raise HTTPException(status_code=404, detail="Purchase not found")
    
    if status == PurchaseStatus.RECEIVED and purchase.status != PurchaseStatus.RECEIVED:
        for item in purchase.items:
            product = db.query(Product).filter(Product.id == item.product_id).first()
            if product:
                product.quantity += item.quantity
    
    purchase.status = status
    db.commit()
    db.refresh(purchase)
    return purchase

@router.delete("/{purchase_id}")
def delete_purchase(
    purchase_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    purchase = db.query(Purchase).filter(Purchase.id == purchase_id).first()
    if not purchase:
        raise HTTPException(status_code=404, detail="Purchase not found")
    
    if purchase.status == PurchaseStatus.RECEIVED:
        for item in purchase.items:
            product = db.query(Product).filter(Product.id == item.product_id).first()
            if product:
                product.quantity -= item.quantity
    
    db.delete(purchase)
    db.commit()
    return {"message": "Purchase deleted successfully"}
