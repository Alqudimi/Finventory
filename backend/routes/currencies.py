from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.models import Currency
from backend.services.schemas import CurrencyCreate, CurrencyResponse
from backend.utils.database import get_db
from backend.utils.auth import get_current_user
from backend.models.user import User

router = APIRouter(prefix="/api/currencies", tags=["Currencies"])

@router.get("/", response_model=List[CurrencyResponse])
def get_currencies(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Currency)
    
    if active_only:
        query = query.filter(Currency.is_active == True)
    
    currencies = query.offset(skip).limit(limit).all()
    return currencies

@router.get("/{currency_id}", response_model=CurrencyResponse)
def get_currency(
    currency_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    currency = db.query(Currency).filter(Currency.id == currency_id).first()
    if not currency:
        raise HTTPException(status_code=404, detail="Currency not found")
    return currency

@router.post("/", response_model=CurrencyResponse)
def create_currency(
    currency: CurrencyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_currency = db.query(Currency).filter(Currency.code == currency.code).first()
    if db_currency:
        raise HTTPException(status_code=400, detail="Currency code already exists")
    
    new_currency = Currency(**currency.dict())
    db.add(new_currency)
    db.commit()
    db.refresh(new_currency)
    return new_currency

@router.put("/{currency_id}", response_model=CurrencyResponse)
def update_currency(
    currency_id: int,
    currency: CurrencyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_currency = db.query(Currency).filter(Currency.id == currency_id).first()
    if not db_currency:
        raise HTTPException(status_code=404, detail="Currency not found")
    
    for key, value in currency.dict().items():
        setattr(db_currency, key, value)
    
    db.commit()
    db.refresh(db_currency)
    return db_currency

@router.delete("/{currency_id}")
def delete_currency(
    currency_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    currency = db.query(Currency).filter(Currency.id == currency_id).first()
    if not currency:
        raise HTTPException(status_code=404, detail="Currency not found")
    
    db.delete(currency)
    db.commit()
    return {"message": "Currency deleted successfully"}
