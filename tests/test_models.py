import pytest
from datetime import datetime, timedelta
from backend.models import (
    User,
    Customer, Supplier, Product,
    Transaction, TransactionType,
    Invoice, InvoiceItem, InvoiceStatus,
    Purchase, PurchaseItem, PurchaseStatus,
    Payment, PaymentMethod, PaymentStatus,
    TaxRate, Currency,
    BankAccount, AccountType,
    Budget, BudgetPeriod,
    FixedAsset, AssetStatus,
    Warehouse, WarehouseStock,
    AuditLog, AuditAction,
    RecurringInvoice, RecurrenceFrequency
)
from backend.models.user import UserRole
from backend.utils.auth import get_password_hash


class TestUserModel:
    def test_create_user(self, db):
        user = User(
            username="testuser",
            email="test@example.com",
            full_name="Test User",
            role=UserRole.ADMIN,
            hashed_password=get_password_hash("password123")
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        assert user.id is not None
        assert user.username == "testuser"
        assert user.role == UserRole.ADMIN


class TestCustomerModel:
    def test_create_customer(self, db):
        customer = Customer(
            name="Test Customer",
            email="customer@test.com",
            phone="1234567890",
            address="123 Test St",
            created_at=datetime.utcnow()
        )
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        assert customer.id is not None
        assert customer.name == "Test Customer"
        assert customer.email == "customer@test.com"


class TestSupplierModel:
    def test_create_supplier(self, db):
        supplier = Supplier(
            name="Test Supplier",
            email="supplier@test.com",
            phone="0987654321",
            address="456 Supplier Ave",
            created_at=datetime.utcnow()
        )
        db.add(supplier)
        db.commit()
        db.refresh(supplier)
        
        assert supplier.id is not None
        assert supplier.name == "Test Supplier"


class TestProductModel:
    def test_create_product(self, db):
        product = Product(
            name="Test Product",
            sku="SKU-001",
            description="A test product",
            price=99.99,
            cost=50.00,
            quantity=100,
            category="Electronics",
            reorder_level=10,
            created_at=datetime.utcnow()
        )
        db.add(product)
        db.commit()
        db.refresh(product)
        
        assert product.id is not None
        assert product.name == "Test Product"
        assert product.price == 99.99
        assert product.quantity == 100


class TestTransactionModel:
    def test_create_transaction(self, db):
        transaction = Transaction(
            type=TransactionType.INCOME,
            amount=1000.00,
            category="Sales",
            description="Test transaction",
            transaction_date=datetime.utcnow(),
            created_at=datetime.utcnow()
        )
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        
        assert transaction.id is not None
        assert transaction.type == TransactionType.INCOME
        assert transaction.amount == 1000.00


class TestInvoiceModel:
    def test_create_invoice(self, db):
        customer = Customer(name="Test Customer", email="test@test.com", created_at=datetime.utcnow())
        db.add(customer)
        db.commit()
        
        invoice = Invoice(
            invoice_number="INV-001",
            customer_id=customer.id,
            status=InvoiceStatus.DRAFT,
            invoice_date=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=30),
            subtotal=100.00,
            tax_amount=10.00,
            discount_amount=0.00,
            total=110.00,
            created_at=datetime.utcnow()
        )
        db.add(invoice)
        db.commit()
        db.refresh(invoice)
        
        assert invoice.id is not None
        assert invoice.invoice_number == "INV-001"
        assert invoice.status == InvoiceStatus.DRAFT


class TestPaymentModel:
    def test_create_payment(self, db):
        payment = Payment(
            amount=100.00,
            payment_method=PaymentMethod.CASH,
            payment_date=datetime.utcnow(),
            reference_number="PAY-001",
            status=PaymentStatus.COMPLETED,
            created_at=datetime.utcnow()
        )
        db.add(payment)
        db.commit()
        db.refresh(payment)
        
        assert payment.id is not None
        assert payment.amount == 100.00
        assert payment.status == PaymentStatus.COMPLETED


class TestTaxRateModel:
    def test_create_tax_rate(self, db):
        tax = TaxRate(
            name="VAT",
            code="VAT20",
            rate=20.0,
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.add(tax)
        db.commit()
        db.refresh(tax)
        
        assert tax.id is not None
        assert tax.rate == 20.0


class TestCurrencyModel:
    def test_create_currency(self, db):
        currency = Currency(
            code="USD",
            name="US Dollar",
            symbol="$",
            exchange_rate=1.0,
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.add(currency)
        db.commit()
        db.refresh(currency)
        
        assert currency.id is not None
        assert currency.code == "USD"


class TestBankAccountModel:
    def test_create_bank_account(self, db):
        account = BankAccount(
            account_name="Main Account",
            account_number="1234567890",
            bank_name="Test Bank",
            account_type=AccountType.CHECKING,
            balance=10000.00,
            created_at=datetime.utcnow()
        )
        db.add(account)
        db.commit()
        db.refresh(account)
        
        assert account.id is not None
        assert account.balance == 10000.00


class TestBudgetModel:
    def test_create_budget(self, db):
        budget = Budget(
            category="Marketing",
            period=BudgetPeriod.MONTHLY,
            start_date=datetime.utcnow(),
            end_date=datetime.utcnow() + timedelta(days=30),
            allocated_amount=5000.00,
            spent_amount=0.00,
            created_at=datetime.utcnow()
        )
        db.add(budget)
        db.commit()
        db.refresh(budget)
        
        assert budget.id is not None
        assert budget.allocated_amount == 5000.00


class TestFixedAssetModel:
    def test_create_fixed_asset(self, db):
        asset = FixedAsset(
            name="Office Equipment",
            asset_tag="ASSET-001",
            category="Equipment",
            purchase_date=datetime.utcnow(),
            purchase_price=5000.00,
            current_value=5000.00,
            depreciation_rate=10.0,
            status=AssetStatus.ACTIVE,
            created_at=datetime.utcnow()
        )
        db.add(asset)
        db.commit()
        db.refresh(asset)
        
        assert asset.id is not None
        assert asset.status == AssetStatus.ACTIVE


class TestWarehouseModel:
    def test_create_warehouse(self, db):
        warehouse = Warehouse(
            name="Main Warehouse",
            code="WH-001",
            location="123 Warehouse St",
            created_at=datetime.utcnow()
        )
        db.add(warehouse)
        db.commit()
        db.refresh(warehouse)
        
        assert warehouse.id is not None
        assert warehouse.code == "WH-001"


class TestAuditLogModel:
    def test_create_audit_log(self, db, admin_user):
        audit = AuditLog(
            user_id=admin_user.id,
            action=AuditAction.CREATE,
            entity_type="Customer",
            entity_id=1,
            timestamp=datetime.utcnow()
        )
        db.add(audit)
        db.commit()
        db.refresh(audit)
        
        assert audit.id is not None
        assert audit.action == AuditAction.CREATE


class TestRecurringInvoiceModel:
    def test_create_recurring_invoice(self, db):
        customer = Customer(name="Test Customer", email="test@test.com", created_at=datetime.utcnow())
        db.add(customer)
        db.commit()
        
        recurring = RecurringInvoice(
            customer_id=customer.id,
            frequency=RecurrenceFrequency.MONTHLY,
            start_date=datetime.utcnow(),
            next_invoice_date=datetime.utcnow() + timedelta(days=30),
            amount=100.00,
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.add(recurring)
        db.commit()
        db.refresh(recurring)
        
        assert recurring.id is not None
        assert recurring.frequency == RecurrenceFrequency.MONTHLY
