import pytest
from datetime import datetime, timedelta
from backend.models import Budget, BudgetPeriod


class TestBudgetRoutes:
    def test_create_budget(self, client, auth_headers):
        response = client.post(
            "/api/budgets/",
            headers=auth_headers,
            json={
                "category": "Marketing",
                "period": "MONTHLY",
                "start_date": datetime.utcnow().isoformat(),
                "end_date": (datetime.utcnow() + timedelta(days=30)).isoformat(),
                "allocated_amount": 5000.00,
                "spent_amount": 0.00
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["category"] == "Marketing"
        assert data["allocated_amount"] == 5000.00
    
    def test_create_budget_unauthorized(self, client):
        response = client.post(
            "/api/budgets/",
            json={"category": "Sales", "allocated_amount": 1000}
        )
        assert response.status_code == 401
    
    def test_get_budgets(self, client, db, auth_headers):
        budgets = [
            Budget(category="Marketing", period=BudgetPeriod.MONTHLY,
                  start_date=datetime.utcnow(), end_date=datetime.utcnow() + timedelta(days=30),
                  allocated_amount=5000, spent_amount=2000),
            Budget(category="Operations", period=BudgetPeriod.YEARLY,
                  start_date=datetime.utcnow(), end_date=datetime.utcnow() + timedelta(days=365),
                  allocated_amount=50000, spent_amount=10000)
        ]
        db.add_all(budgets)
        db.commit()
        
        response = client.get("/api/budgets/", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2
    
    def test_get_budget_by_id(self, client, db, auth_headers):
        budget = Budget(
            category="IT", period=BudgetPeriod.QUARTERLY,
            start_date=datetime.utcnow(), end_date=datetime.utcnow() + timedelta(days=90),
            allocated_amount=15000, spent_amount=5000
        )
        db.add(budget)
        db.commit()
        db.refresh(budget)
        
        response = client.get(f"/api/budgets/{budget.id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == budget.id
