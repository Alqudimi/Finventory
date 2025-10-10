from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from backend.models.user import UserRole
from backend.models.transaction import TransactionType
from backend.models.invoice import InvoiceStatus
from backend.models.purchase import PurchaseStatus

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
