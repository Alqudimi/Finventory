from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.models import TaxRate
from backend.services.schemas import TaxRateCreate, TaxRateResponse
from backend.utils.database import get_db
from backend.utils.auth import get_current_user
from backend.models.user import User

router = APIRouter(prefix="/api/taxes", tags=["Taxes"])

@router.get("/", response_model=List[TaxRateResponse])
def get_tax_rates(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(TaxRate)
    
    if active_only:
        query = query.filter(TaxRate.is_active == True)
    
    tax_rates = query.offset(skip).limit(limit).all()
    return tax_rates

@router.get("/{tax_id}", response_model=TaxRateResponse)
def get_tax_rate(
    tax_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tax_rate = db.query(TaxRate).filter(TaxRate.id == tax_id).first()
    if not tax_rate:
        raise HTTPException(status_code=404, detail="Tax rate not found")
    return tax_rate

@router.post("/", response_model=TaxRateResponse)
def create_tax_rate(
    tax_rate: TaxRateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_tax = db.query(TaxRate).filter(TaxRate.code == tax_rate.code).first()
    if db_tax:
        raise HTTPException(status_code=400, detail="Tax code already exists")
    
    new_tax_rate = TaxRate(**tax_rate.dict())
    db.add(new_tax_rate)
    db.commit()
    db.refresh(new_tax_rate)
    return new_tax_rate

@router.put("/{tax_id}", response_model=TaxRateResponse)
def update_tax_rate(
    tax_id: int,
    tax_rate: TaxRateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_tax_rate = db.query(TaxRate).filter(TaxRate.id == tax_id).first()
    if not db_tax_rate:
        raise HTTPException(status_code=404, detail="Tax rate not found")
    
    for key, value in tax_rate.dict().items():
        setattr(db_tax_rate, key, value)
    
    db.commit()
    db.refresh(db_tax_rate)
    return db_tax_rate

@router.delete("/{tax_id}")
def delete_tax_rate(
    tax_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    tax_rate = db.query(TaxRate).filter(TaxRate.id == tax_id).first()
    if not tax_rate:
        raise HTTPException(status_code=404, detail="Tax rate not found")
    
    db.delete(tax_rate)
    db.commit()
    return {"message": "Tax rate deleted successfully"}
