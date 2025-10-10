from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Enum as SQLEnum
from datetime import datetime
import enum
from backend.utils.database import Base

class AccountType(str, enum.Enum):
    CHECKING = "checking"
    SAVINGS = "savings"
    CREDIT_CARD = "credit_card"
    CASH = "cash"

class BankAccount(Base):
    __tablename__ = "bank_accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    account_number = Column(String, nullable=True)
    account_type = Column(SQLEnum(AccountType), default=AccountType.CHECKING)
    bank_name = Column(String, nullable=True)
    current_balance = Column(Float, default=0.0)
    opening_balance = Column(Float, default=0.0)
    currency_code = Column(String(3), default="USD")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class BankReconciliation(Base):
    __tablename__ = "bank_reconciliations"
    
    id = Column(Integer, primary_key=True, index=True)
    bank_account_id = Column(Integer, nullable=False)
    reconciliation_date = Column(DateTime, nullable=False)
    statement_balance = Column(Float, nullable=False)
    book_balance = Column(Float, nullable=False)
    difference = Column(Float, nullable=False)
    is_reconciled = Column(Boolean, default=False)
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
