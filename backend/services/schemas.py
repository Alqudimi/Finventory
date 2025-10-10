from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from backend.models.user import UserRole
from backend.models.transaction import TransactionType
from backend.models.invoice import InvoiceStatus
from backend.models.purchase import PurchaseStatus
from backend.models.payment import PaymentMethod, PaymentStatus
from backend.models.recurring_invoice import RecurrenceFrequency
from backend.models.bank_account import AccountType
from backend.models.budget import BudgetPeriod
from backend.models.asset import AssetStatus
from backend.models.audit import AuditAction

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: str
    role: UserRole = UserRole.ACCOUNTANT

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: str
    role: UserRole
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

class CustomerCreate(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    company: Optional[str] = None

class CustomerResponse(BaseModel):
    id: int
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    company: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class SupplierCreate(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    company: Optional[str] = None

class SupplierResponse(BaseModel):
    id: int
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    company: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class ProductCreate(BaseModel):
    name: str
    sku: str
    description: Optional[str] = None
    category: Optional[str] = None
    unit_price: float
    cost_price: float
    quantity: int = 0
    reorder_level: int = 10
    unit: str = "pcs"

class ProductResponse(BaseModel):
    id: int
    name: str
    sku: str
    description: Optional[str] = None
    category: Optional[str] = None
    unit_price: float
    cost_price: float
    quantity: int
    reorder_level: int
    unit: str
    created_at: datetime

    class Config:
        from_attributes = True

class TransactionCreate(BaseModel):
    type: TransactionType
    amount: float
    category: Optional[str] = None
    description: Optional[str] = None
    reference: Optional[str] = None
    customer_id: Optional[int] = None
    supplier_id: Optional[int] = None
    transaction_date: datetime

class TransactionResponse(BaseModel):
    id: int
    type: TransactionType
    amount: float
    category: Optional[str] = None
    description: Optional[str] = None
    reference: Optional[str] = None
    customer_id: Optional[int] = None
    supplier_id: Optional[int] = None
    transaction_date: datetime
    created_at: datetime

    class Config:
        from_attributes = True

class InvoiceItemCreate(BaseModel):
    product_id: int
    description: str
    quantity: int
    unit_price: float

class InvoiceItemResponse(BaseModel):
    id: int
    product_id: int
    description: str
    quantity: int
    unit_price: float
    total: float

    class Config:
        from_attributes = True

class InvoiceCreate(BaseModel):
    customer_id: int
    items: List[InvoiceItemCreate]
    tax: float = 0
    discount: float = 0
    notes: Optional[str] = None
    invoice_date: datetime
    due_date: datetime

class InvoiceResponse(BaseModel):
    id: int
    invoice_number: str
    customer_id: int
    status: InvoiceStatus
    subtotal: float
    tax: float
    discount: float
    total: float
    notes: Optional[str] = None
    invoice_date: datetime
    due_date: datetime
    items: List[InvoiceItemResponse]
    created_at: datetime

    class Config:
        from_attributes = True

class PurchaseItemCreate(BaseModel):
    product_id: int
    description: str
    quantity: int
    unit_price: float

class PurchaseItemResponse(BaseModel):
    id: int
    product_id: int
    description: str
    quantity: int
    unit_price: float
    total: float

    class Config:
        from_attributes = True

class PurchaseCreate(BaseModel):
    supplier_id: int
    items: List[PurchaseItemCreate]
    tax: float = 0
    notes: Optional[str] = None
    purchase_date: datetime

class PurchaseResponse(BaseModel):
    id: int
    purchase_number: str
    supplier_id: int
    status: PurchaseStatus
    subtotal: float
    tax: float
    total: float
    notes: Optional[str] = None
    purchase_date: datetime
    items: List[PurchaseItemResponse]
    created_at: datetime

    class Config:
        from_attributes = True

class DashboardMetrics(BaseModel):
    total_sales: float
    total_expenses: float
    total_profit: float
    stock_value: float
    low_stock_count: int
    total_customers: int
    total_suppliers: int
    pending_invoices: int
    recent_transactions: List[TransactionResponse]
    top_products: List[ProductResponse]

# Payment Schemas
class PaymentCreate(BaseModel):
    invoice_id: Optional[int] = None
    purchase_id: Optional[int] = None
    amount: float
    payment_method: PaymentMethod
    reference_number: Optional[str] = None
    transaction_id: Optional[str] = None
    payment_date: datetime
    notes: Optional[str] = None

class PaymentResponse(BaseModel):
    id: int
    invoice_id: Optional[int] = None
    purchase_id: Optional[int] = None
    amount: float
    payment_method: PaymentMethod
    payment_status: PaymentStatus
    reference_number: Optional[str] = None
    transaction_id: Optional[str] = None
    payment_date: datetime
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Tax Schemas
class TaxRateCreate(BaseModel):
    name: str
    code: str
    rate: float
    description: Optional[str] = None
    is_active: bool = True
    is_compound: bool = False

class TaxRateResponse(BaseModel):
    id: int
    name: str
    code: str
    rate: float
    description: Optional[str] = None
    is_active: bool
    is_compound: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Recurring Invoice Schemas
class RecurringInvoiceCreate(BaseModel):
    customer_id: int
    frequency: RecurrenceFrequency
    start_date: datetime
    end_date: Optional[datetime] = None
    amount: float
    description: Optional[str] = None
    auto_send: bool = False

class RecurringInvoiceResponse(BaseModel):
    id: int
    customer_id: int
    template_number: str
    frequency: RecurrenceFrequency
    start_date: datetime
    end_date: Optional[datetime] = None
    next_invoice_date: datetime
    amount: float
    description: Optional[str] = None
    is_active: bool
    auto_send: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Currency Schemas
class CurrencyCreate(BaseModel):
    code: str
    name: str
    symbol: str
    exchange_rate: float = 1.0
    is_base: bool = False
    is_active: bool = True

class CurrencyResponse(BaseModel):
    id: int
    code: str
    name: str
    symbol: str
    exchange_rate: float
    is_base: bool
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Bank Account Schemas
class BankAccountCreate(BaseModel):
    name: str
    account_number: Optional[str] = None
    account_type: AccountType
    bank_name: Optional[str] = None
    opening_balance: float = 0.0
    currency_code: str = "USD"

class BankAccountResponse(BaseModel):
    id: int
    name: str
    account_number: Optional[str] = None
    account_type: AccountType
    bank_name: Optional[str] = None
    current_balance: float
    opening_balance: float
    currency_code: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class BankReconciliationCreate(BaseModel):
    bank_account_id: int
    reconciliation_date: datetime
    statement_balance: float
    book_balance: float
    notes: Optional[str] = None

class BankReconciliationResponse(BaseModel):
    id: int
    bank_account_id: int
    reconciliation_date: datetime
    statement_balance: float
    book_balance: float
    difference: float
    is_reconciled: bool
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Budget Schemas
class BudgetCreate(BaseModel):
    category: str
    period: BudgetPeriod
    start_date: datetime
    end_date: datetime
    allocated_amount: float
    description: Optional[str] = None

class BudgetResponse(BaseModel):
    id: int
    category: str
    period: BudgetPeriod
    start_date: datetime
    end_date: datetime
    allocated_amount: float
    spent_amount: float
    description: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Fixed Asset Schemas
class FixedAssetCreate(BaseModel):
    name: str
    asset_tag: str
    category: str
    purchase_date: datetime
    purchase_price: float
    depreciation_rate: float = 0.0
    useful_life_years: int = 1
    salvage_value: float = 0.0
    location: Optional[str] = None
    description: Optional[str] = None
    serial_number: Optional[str] = None

class FixedAssetResponse(BaseModel):
    id: int
    name: str
    asset_tag: str
    category: str
    purchase_date: datetime
    purchase_price: float
    current_value: float
    depreciation_rate: float
    useful_life_years: int
    salvage_value: float
    status: AssetStatus
    location: Optional[str] = None
    description: Optional[str] = None
    serial_number: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Warehouse Schemas
class WarehouseCreate(BaseModel):
    name: str
    code: str
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    phone: Optional[str] = None

class WarehouseResponse(BaseModel):
    id: int
    name: str
    code: str
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    phone: Optional[str] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class WarehouseStockCreate(BaseModel):
    warehouse_id: int
    product_id: int
    quantity: int
    reorder_level: int = 10

class WarehouseStockResponse(BaseModel):
    id: int
    warehouse_id: int
    product_id: int
    quantity: int
    reorder_level: int
    created_at: datetime

    class Config:
        from_attributes = True

class StockTransferCreate(BaseModel):
    from_warehouse_id: int
    to_warehouse_id: int
    product_id: int
    quantity: int
    notes: Optional[str] = None

class StockTransferResponse(BaseModel):
    id: int
    from_warehouse_id: int
    to_warehouse_id: int
    product_id: int
    quantity: int
    transfer_date: datetime
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Audit Log Schema
class AuditLogResponse(BaseModel):
    id: int
    user_id: int
    action: AuditAction
    entity_type: str
    entity_id: Optional[int] = None
    old_values: Optional[str] = None
    new_values: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    timestamp: datetime

    class Config:
        from_attributes = True
