import pytest
from datetime import datetime, timedelta
from backend.utils.analytics import (
    get_sales_trend,
    get_expense_trend,
    get_category_breakdown,
    get_top_products_by_revenue,
    get_invoice_status_summary,
    calculate_profit_margin,
    predict_next_month_sales
)
from backend.models import (
    Transaction, TransactionType,
    Product, Invoice, InvoiceStatus, InvoiceItem,
    Customer
)


class TestSalesTrend:
    def test_get_sales_trend_empty(self, db):
        trend = get_sales_trend(db)
        assert isinstance(trend, list)
    
    def test_get_sales_trend_with_data(self, db):
        for i in range(5):
            transaction = Transaction(
                type=TransactionType.INCOME,
                amount=1000.00 + (i * 100),
                category="Sales",
                description=f"Sale {i}",
                transaction_date=datetime.utcnow() - timedelta(days=i*30)
            )
            db.add(transaction)
        db.commit()
        
        trend = get_sales_trend(db, months=6)
        assert isinstance(trend, list)
        assert len(trend) > 0


class TestExpenseTrend:
    def test_get_expense_trend_with_data(self, db):
        for i in range(3):
            transaction = Transaction(
                type=TransactionType.EXPENSE,
                amount=500.00 + (i * 50),
                category="Office",
                description=f"Expense {i}",
                transaction_date=datetime.utcnow() - timedelta(days=i*30)
            )
            db.add(transaction)
        db.commit()
        
        trend = get_expense_trend(db, months=6)
        assert isinstance(trend, list)


class TestCategoryBreakdown:
    def test_category_breakdown_sales(self, db):
        transactions = [
            Transaction(type=TransactionType.INCOME, amount=1000.00, category="Sales", transaction_date=datetime.utcnow()),
            Transaction(type=TransactionType.INCOME, amount=500.00, category="Services", transaction_date=datetime.utcnow()),
            Transaction(type=TransactionType.INCOME, amount=750.00, category="Sales", transaction_date=datetime.utcnow()),
        ]
        db.add_all(transactions)
        db.commit()
        
        breakdown = get_category_breakdown(db, TransactionType.INCOME)
        assert isinstance(breakdown, list)
        assert len(breakdown) > 0
        
        sales_category = next((item for item in breakdown if item["category"] == "Sales"), None)
        assert sales_category is not None
        assert sales_category["amount"] == 1750.00
    
    def test_category_breakdown_expenses(self, db):
        transactions = [
            Transaction(type=TransactionType.EXPENSE, amount=200.00, category="Office", transaction_date=datetime.utcnow()),
            Transaction(type=TransactionType.EXPENSE, amount=300.00, category="Marketing", transaction_date=datetime.utcnow()),
        ]
        db.add_all(transactions)
        db.commit()
        
        breakdown = get_category_breakdown(db, TransactionType.EXPENSE)
        assert isinstance(breakdown, list)
        assert len(breakdown) == 2


class TestTopProducts:
    def test_top_products_by_revenue(self, db):
        customer = Customer(name="Test Customer", email="test@test.com")
        db.add(customer)
        db.commit()
        
        products = []
        for i in range(5):
            product = Product(
                name=f"Product {i}",
                sku=f"SKU-{i}",
                price=100.00 + (i * 10),
                cost=50.00,
                quantity=100
            )
            db.add(product)
            products.append(product)
        db.commit()
        
        for i, product in enumerate(products):
            invoice = Invoice(
                invoice_number=f"INV-{i}",
                customer_id=customer.id,
                status=InvoiceStatus.PAID,
                invoice_date=datetime.utcnow(),
                due_date=datetime.utcnow() + timedelta(days=30),
                subtotal=(i + 1) * 100,
                tax_amount=0,
                discount_amount=0,
                total=(i + 1) * 100
            )
            db.add(invoice)
            db.commit()
            
            item = InvoiceItem(
                invoice_id=invoice.id,
                product_id=product.id,
                quantity=i + 1,
                unit_price=100.00
            )
            db.add(item)
        db.commit()
        
        top_products = get_top_products_by_revenue(db, limit=3)
        assert isinstance(top_products, list)
        assert len(top_products) <= 3


class TestInvoiceStatusSummary:
    def test_invoice_status_summary(self, db):
        customer = Customer(name="Test Customer", email="test@test.com")
        db.add(customer)
        db.commit()
        
        invoices = [
            Invoice(invoice_number="INV-1", customer_id=customer.id, status=InvoiceStatus.DRAFT, 
                   invoice_date=datetime.utcnow(), due_date=datetime.utcnow() + timedelta(days=30),
                   subtotal=100, tax_amount=0, discount_amount=0, total=100),
            Invoice(invoice_number="INV-2", customer_id=customer.id, status=InvoiceStatus.SENT,
                   invoice_date=datetime.utcnow(), due_date=datetime.utcnow() + timedelta(days=30),
                   subtotal=200, tax_amount=0, discount_amount=0, total=200),
            Invoice(invoice_number="INV-3", customer_id=customer.id, status=InvoiceStatus.PAID,
                   invoice_date=datetime.utcnow(), due_date=datetime.utcnow() + timedelta(days=30),
                   subtotal=300, tax_amount=0, discount_amount=0, total=300),
        ]
        db.add_all(invoices)
        db.commit()
        
        summary = get_invoice_status_summary(db)
        assert isinstance(summary, list)
        assert len(summary) > 0


class TestProfitMargin:
    def test_calculate_profit_margin_with_data(self, db):
        transactions = [
            Transaction(type=TransactionType.INCOME, amount=10000.00, category="Sales", transaction_date=datetime.utcnow()),
            Transaction(type=TransactionType.EXPENSE, amount=6000.00, category="Cost", transaction_date=datetime.utcnow()),
        ]
        db.add_all(transactions)
        db.commit()
        
        margin = calculate_profit_margin(db)
        assert isinstance(margin, dict)
        assert "profit_margin" in margin
        assert margin["profit_margin"] == 40.0
    
    def test_calculate_profit_margin_no_revenue(self, db):
        margin = calculate_profit_margin(db)
        assert margin["profit_margin"] == 0.0


class TestSalesPrediction:
    def test_predict_next_month_sales(self, db):
        for i in range(6):
            transaction = Transaction(
                type=TransactionType.INCOME,
                amount=1000.00 + (i * 100),
                category="Sales",
                transaction_date=datetime.utcnow() - timedelta(days=i*30)
            )
            db.add(transaction)
        db.commit()
        
        prediction = predict_next_month_sales(db)
        assert isinstance(prediction, float)
        assert prediction >= 0
