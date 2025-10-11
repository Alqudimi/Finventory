import pytest
from datetime import datetime
from backend.models import (
    Transaction, TransactionType,
    Invoice, InvoiceStatus, Customer,
    Product
)


class TestDashboardRoutes:
    def test_get_dashboard_metrics(self, client, db, auth_headers):
        customer = Customer(name="Test Customer", email="test@test.com")
        db.add(customer)
        db.commit()
        
        transactions = [
            Transaction(type=TransactionType.INCOME, amount=5000.00, 
                       category="Sales", transaction_date=datetime.utcnow()),
            Transaction(type=TransactionType.EXPENSE, amount=2000.00,
                       category="Expenses", transaction_date=datetime.utcnow())
        ]
        db.add_all(transactions)
        
        products = [
            Product(name="Product 1", sku="SKU1", price=100, cost=50, quantity=10),
            Product(name="Product 2", sku="SKU2", price=200, cost=100, quantity=5)
        ]
        db.add_all(products)
        
        db.commit()
        
        response = client.get("/api/dashboard/metrics", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "total_revenue" in data
        assert "total_expenses" in data
        assert "net_profit" in data
        assert "total_customers" in data
        assert "total_products" in data
    
    def test_dashboard_metrics_calculations(self, client, db, auth_headers):
        transactions = [
            Transaction(type=TransactionType.INCOME, amount=10000.00,
                       category="Sales", transaction_date=datetime.utcnow()),
            Transaction(type=TransactionType.EXPENSE, amount=4000.00,
                       category="Costs", transaction_date=datetime.utcnow())
        ]
        db.add_all(transactions)
        db.commit()
        
        response = client.get("/api/dashboard/metrics", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_revenue"] == 10000.00
        assert data["total_expenses"] == 4000.00
        assert data["net_profit"] == 6000.00
