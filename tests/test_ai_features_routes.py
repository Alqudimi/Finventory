import pytest
from backend.models import Transaction, TransactionType, Customer, Product


class TestAIFeaturesRoutes:
    def test_categorize_transaction(self, client, auth_headers):
        response = client.post(
            "/api/ai/categorize-transaction",
            headers=auth_headers,
            json={
                "description": "Office supplies purchase",
                "amount": 100.00,
                "transaction_type": "EXPENSE"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "category" in data
        assert "confidence" in data
        assert "reasoning" in data
    
    def test_generate_product_description(self, client, auth_headers):
        response = client.post(
            "/api/ai/generate-product-description",
            headers=auth_headers,
            json={
                "product_name": "Wireless Mouse",
                "category": "Electronics",
                "price": 29.99
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "description" in data
        assert "features" in data
    
    def test_get_financial_insights(self, client, db, auth_headers):
        transactions = [
            Transaction(type=TransactionType.INCOME, amount=10000, category="Sales", description="Sales"),
            Transaction(type=TransactionType.EXPENSE, amount=5000, category="Cost", description="Cost")
        ]
        db.add_all(transactions)
        db.commit()
        
        response = client.get("/api/ai/financial-insights", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "insights" in data
    
    def test_chat_with_assistant(self, client, auth_headers):
        response = client.post(
            "/api/ai/chat",
            headers=auth_headers,
            json={"message": "What is profit margin?"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "response" in data
    
    def test_ai_features_unauthorized(self, client):
        response = client.post(
            "/api/ai/categorize-transaction",
            json={"description": "test", "amount": 100}
        )
        assert response.status_code == 401
