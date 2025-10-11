import pytest
from datetime import datetime
from backend.models import Transaction, TransactionType


class TestAnalyticsRoutes:
    def test_get_sales_trend(self, client, db, auth_headers):
        transactions = [
            Transaction(type=TransactionType.INCOME, amount=1000, category="Sales",
                       description="Sale 1", transaction_date=datetime.utcnow())
        ]
        db.add_all(transactions)
        db.commit()
        
        response = client.get("/api/analytics/sales-trend", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_expense_trend(self, client, db, auth_headers):
        transactions = [
            Transaction(type=TransactionType.EXPENSE, amount=500, category="Office",
                       description="Expense 1", transaction_date=datetime.utcnow())
        ]
        db.add_all(transactions)
        db.commit()
        
        response = client.get("/api/analytics/expense-trend", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_sales_by_category(self, client, db, auth_headers):
        transactions = [
            Transaction(type=TransactionType.INCOME, amount=1000, category="Sales",
                       description="Sale", transaction_date=datetime.utcnow())
        ]
        db.add_all(transactions)
        db.commit()
        
        response = client.get("/api/analytics/sales-by-category", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_profit_margin(self, client, db, auth_headers):
        transactions = [
            Transaction(type=TransactionType.INCOME, amount=10000, category="Sales",
                       description="Revenue", transaction_date=datetime.utcnow()),
            Transaction(type=TransactionType.EXPENSE, amount=6000, category="Costs",
                       description="Cost", transaction_date=datetime.utcnow())
        ]
        db.add_all(transactions)
        db.commit()
        
        response = client.get("/api/analytics/profit-margin", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "profit_margin" in data
    
    def test_analytics_unauthorized(self, client):
        response = client.get("/api/analytics/sales-trend")
        assert response.status_code == 401
