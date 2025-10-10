from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from backend.models import BankAccount, BankReconciliation
from backend.services.schemas import (
    BankAccountCreate, BankAccountResponse,
    BankReconciliationCreate, BankReconciliationResponse
)
from backend.utils.database import get_db
from backend.utils.auth import get_current_user
from backend.models.user import User

router = APIRouter(prefix="/api/bank-accounts", tags=["Bank Accounts"])

@router.get("/", response_model=List[BankAccountResponse])
def get_bank_accounts(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(BankAccount)
    
    if active_only:
        query = query.filter(BankAccount.is_active == True)
    
    bank_accounts = query.offset(skip).limit(limit).all()
    return bank_accounts

@router.get("/{account_id}", response_model=BankAccountResponse)
def get_bank_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    bank_account = db.query(BankAccount).filter(BankAccount.id == account_id).first()
    if not bank_account:
        raise HTTPException(status_code=404, detail="Bank account not found")
    return bank_account

@router.post("/", response_model=BankAccountResponse)
def create_bank_account(
    bank_account: BankAccountCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_bank_account = BankAccount(**bank_account.dict())
    new_bank_account.current_balance = bank_account.opening_balance
    db.add(new_bank_account)
    db.commit()
    db.refresh(new_bank_account)
    return new_bank_account

@router.put("/{account_id}", response_model=BankAccountResponse)
def update_bank_account(
    account_id: int,
    bank_account: BankAccountCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_bank_account = db.query(BankAccount).filter(BankAccount.id == account_id).first()
    if not db_bank_account:
        raise HTTPException(status_code=404, detail="Bank account not found")
    
    for key, value in bank_account.dict().items():
        setattr(db_bank_account, key, value)
    
    db.commit()
    db.refresh(db_bank_account)
    return db_bank_account

@router.delete("/{account_id}")
def delete_bank_account(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    bank_account = db.query(BankAccount).filter(BankAccount.id == account_id).first()
    if not bank_account:
        raise HTTPException(status_code=404, detail="Bank account not found")
    
    db.delete(bank_account)
    db.commit()
    return {"message": "Bank account deleted successfully"}

@router.get("/{account_id}/reconciliations", response_model=List[BankReconciliationResponse])
def get_reconciliations(
    account_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    reconciliations = db.query(BankReconciliation).filter(
        BankReconciliation.bank_account_id == account_id
    ).all()
    return reconciliations

@router.post("/reconciliations", response_model=BankReconciliationResponse)
def create_reconciliation(
    reconciliation: BankReconciliationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    difference = reconciliation.statement_balance - reconciliation.book_balance
    new_reconciliation = BankReconciliation(
        **reconciliation.dict(),
        difference=difference,
        is_reconciled=(abs(difference) < 0.01)
    )
    db.add(new_reconciliation)
    db.commit()
    db.refresh(new_reconciliation)
    return new_reconciliation
