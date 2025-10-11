import pytest
from backend.utils.ai_helper import (
    categorize_transaction,
    generate_product_description,
    generate_financial_insights,
    chat_with_ai_assistant,
    generate_invoice_summary,
    forecast_product_demand,
    detect_transaction_fraud,
    forecast_cash_flow,
    generate_smart_alerts
)


class TestAIHelperFunctions:
    def test_categorize_transaction_without_api_key(self):
        result = categorize_transaction(
            description="Office supplies purchase",
            amount=100.00,
            transaction_type="EXPENSE"
        )
        
        assert result is not None
        assert "category" in result
        assert "confidence" in result
        assert "reasoning" in result
    
    def test_generate_product_description_without_api_key(self):
        result = generate_product_description(
            product_name="Test Product",
            category="Electronics",
            price=99.99
        )
        
        assert result is not None
        assert "description" in result
        assert "features" in result
        assert "selling_points" in result
        assert isinstance(result["features"], list)
    
    def test_generate_financial_insights_without_api_key(self):
        financial_data = {
            "total_revenue": 100000,
            "total_expenses": 60000,
            "net_profit": 40000,
            "profit_margin": 40.0
        }
        
        result = generate_financial_insights(financial_data)
        
        assert result is not None
        assert "insights" in result
        assert "recommendations" in result
        assert "risk_factors" in result
        assert "opportunities" in result
    
    def test_chat_with_ai_assistant_without_api_key(self):
        result = chat_with_ai_assistant(
            user_message="What is profit margin?",
            business_context={"revenue": 10000}
        )
        
        assert result is not None
        assert isinstance(result, str)
        assert len(result) > 0
    
    def test_generate_invoice_summary_without_api_key(self):
        invoice_data = {
            "invoice_number": "INV-001",
            "customer_name": "Test Customer",
            "total": 1000.00,
            "status": "SENT",
            "due_date": "2024-12-31"
        }
        
        result = generate_invoice_summary(invoice_data)
        
        assert result is not None
        assert isinstance(result, str)
        assert "INV-001" in result
    
    def test_forecast_product_demand_without_api_key(self):
        product_data = {
            "name": "Test Product",
            "category": "Electronics",
            "current_stock": 50,
            "reorder_level": 10
        }
        sales_history = []
        
        result = forecast_product_demand(product_data, sales_history)
        
        assert result is not None
        assert "product_name" in result
        assert "predicted_demand" in result
        assert "confidence" in result
    
    def test_detect_transaction_fraud_without_api_key(self):
        transaction_data = {
            "amount": 10000,
            "type": "EXPENSE",
            "description": "Large purchase",
            "date": "2024-01-01"
        }
        user_history = []
        
        result = detect_transaction_fraud(transaction_data, user_history)
        
        assert result is not None
        assert "is_suspicious" in result
        assert "risk_score" in result
        assert "reasons" in result
    
    def test_forecast_cash_flow_without_api_key(self):
        financial_data = {
            "current_balance": 50000,
            "avg_monthly_revenue": 20000,
            "avg_monthly_expenses": 15000
        }
        
        result = forecast_cash_flow(financial_data)
        
        assert result is not None
        assert "next_30_days" in result
        assert "next_60_days" in result
        assert "next_90_days" in result
        assert "trend" in result
    
    def test_generate_smart_alerts_without_api_key(self):
        business_data = {
            "monthly_revenue": 50000,
            "monthly_expenses": 30000,
            "profit_margin": 40
        }
        
        result = generate_smart_alerts(business_data)
        
        assert result is not None
        assert isinstance(result, list)
        assert len(result) > 0
        assert "alert_type" in result[0]
        assert "priority" in result[0]
