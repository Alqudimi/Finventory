import pytest
from datetime import datetime
from backend.models import Transaction, TransactionType, Product


class TestReportsRoutes:
    def test_export_sales_csv(self, client, db, auth_headers):
        transactions = [
            Transaction(type=TransactionType.INCOME, amount=1000, category="Sales",
                       description="Sale 1", transaction_date=datetime.utcnow())
        ]
        db.add_all(transactions)
        db.commit()
        
        response = client.get("/api/reports/sales/csv", headers=auth_headers)
        assert response.status_code == 200
        assert "text/csv" in response.headers.get("content-type", "")
    
    def test_export_expenses_csv(self, client, db, auth_headers):
        transactions = [
            Transaction(type=TransactionType.EXPENSE, amount=500, category="Office",
                       description="Expense 1", transaction_date=datetime.utcnow())
        ]
        db.add_all(transactions)
        db.commit()
        
        response = client.get("/api/reports/expenses/csv", headers=auth_headers)
        assert response.status_code == 200
        assert "text/csv" in response.headers.get("content-type", "")
    
    def test_export_inventory_csv(self, client, db, auth_headers):
        products = [
            Product(name="Product 1", sku="SKU1", price=100, cost=50, quantity=10),
            Product(name="Product 2", sku="SKU2", price=200, cost=100, quantity=20)
        ]
        db.add_all(products)
        db.commit()
        
        response = client.get("/api/reports/inventory/csv", headers=auth_headers)
        assert response.status_code == 200
        assert "text/csv" in response.headers.get("content-type", "")
    
    def test_export_profit_loss_pdf(self, client, db, auth_headers):
        transactions = [
            Transaction(type=TransactionType.INCOME, amount=10000, category="Sales",
                       description="Revenue", transaction_date=datetime.utcnow()),
            Transaction(type=TransactionType.EXPENSE, amount=6000, category="Costs",
                       description="Costs", transaction_date=datetime.utcnow())
        ]
        db.add_all(transactions)
        db.commit()
        
        response = client.get("/api/reports/profit-loss/pdf", headers=auth_headers)
        assert response.status_code == 200
        assert "application/pdf" in response.headers.get("content-type", "")
    
    def test_reports_unauthorized(self, client):
        response = client.get("/api/reports/sales/csv")
        assert response.status_code == 401
