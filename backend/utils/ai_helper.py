import json
import logging
import os
from typing import Dict, List, Optional
from google import genai
from google.genai import types
from pydantic import BaseModel

# IMPORTANT: KEEP THIS COMMENT
# Follow these instructions when using this blueprint:
# - Note that the newest Gemini model series is "gemini-2.5-flash" or gemini-2.5-pro"
#   - do not change this unless explicitly requested by the user
# This API key is from Gemini Developer API Key, not vertex AI API Key
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
client = None
if GEMINI_API_KEY:
    client = genai.Client(api_key=GEMINI_API_KEY)


class TransactionCategory(BaseModel):
    category: str
    confidence: float
    reasoning: str


class ProductDescription(BaseModel):
    description: str
    features: List[str]
    selling_points: List[str]


class FinancialInsight(BaseModel):
    insights: List[str]
    recommendations: List[str]
    risk_factors: List[str]
    opportunities: List[str]


class DemandForecast(BaseModel):
    product_name: str
    predicted_demand: int
    confidence: float
    reasoning: str
    recommended_reorder_quantity: int
    trend: str


class FraudAnalysis(BaseModel):
    is_suspicious: bool
    risk_score: float
    reasons: List[str]
    recommendations: List[str]


class CashFlowForecast(BaseModel):
    next_30_days: float
    next_60_days: float
    next_90_days: float
    trend: str
    insights: List[str]
    warnings: List[str]


class SmartAlert(BaseModel):
    alert_type: str
    priority: str
    message: str
    action_items: List[str]


def categorize_transaction(description: str, amount: float, transaction_type: str) -> Dict:
    """Use AI to automatically categorize a transaction."""
    if not client:
        return {
            "category": "Other",
            "confidence": 0.0,
            "reasoning": "AI features not available - GEMINI_API_KEY not configured"
        }
    
    try:
        system_prompt = (
            "You are a financial transaction categorization expert. "
            "Analyze the transaction and assign it to the most appropriate category. "
            "Choose from these categories: Office Supplies, Utilities, Payroll, Marketing, "
            "Sales, Services, Equipment, Inventory, Rent, Insurance, Travel, Meals, "
            "Professional Services, Software, Maintenance, Other. "
            "Provide a confidence score (0-1) and brief reasoning."
        )

        prompt = f"""
Transaction Type: {transaction_type}
Amount: ${amount}
Description: {description}

Categorize this transaction.
"""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[types.Content(role="user", parts=[types.Part(text=prompt)])],
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                response_schema=TransactionCategory,
            ),
        )

        if response.text:
            data = json.loads(response.text)
            return TransactionCategory(**data).dict()
        else:
            raise ValueError("Empty response from model")

    except Exception as e:
        logging.error(f"Failed to categorize transaction: {e}")
        return {
            "category": "Other",
            "confidence": 0.0,
            "reasoning": f"Error: {str(e)}"
        }


def generate_product_description(product_name: str, category: str, price: float, existing_description: Optional[str] = None) -> Dict:
    """Generate smart product descriptions with AI."""
    if not client:
        return {
            "description": f"High-quality {product_name} in the {category} category.",
            "features": ["Quality product", "Reliable performance"],
            "selling_points": ["Great value for money", "AI features not available"]
        }
    
    try:
        system_prompt = (
            "You are a professional product copywriter. Generate compelling, "
            "accurate product descriptions that highlight key features and benefits."
        )

        prompt = f"""
Product Name: {product_name}
Category: {category}
Price: ${price}
{f"Current Description: {existing_description}" if existing_description else ""}

Generate a compelling product description with key features and selling points.
"""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[types.Content(role="user", parts=[types.Part(text=prompt)])],
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                response_schema=ProductDescription,
            ),
        )

        if response.text:
            data = json.loads(response.text)
            return ProductDescription(**data).dict()
        else:
            raise ValueError("Empty response from model")

    except Exception as e:
        logging.error(f"Failed to generate product description: {e}")
        return {
            "description": f"High-quality {product_name} in the {category} category.",
            "features": ["Quality product", "Reliable performance"],
            "selling_points": ["Great value for money"]
        }


def generate_financial_insights(financial_data: Dict) -> Dict:
    """Generate AI-powered financial insights and recommendations."""
    if not client:
        return {
            "insights": ["AI features not available - GEMINI_API_KEY not configured"],
            "recommendations": ["Please configure AI to get insights."],
            "risk_factors": ["Unable to analyze without AI."],
            "opportunities": ["Configure AI to discover opportunities."]
        }
    
    try:
        system_prompt = (
            "You are a financial advisor and business analyst. Analyze the financial data "
            "and provide actionable insights, recommendations, risk factors, and opportunities."
        )

        prompt = f"""
Financial Summary:
- Total Revenue: ${financial_data.get('total_revenue', 0)}
- Total Expenses: ${financial_data.get('total_expenses', 0)}
- Net Profit: ${financial_data.get('net_profit', 0)}
- Profit Margin: {financial_data.get('profit_margin', 0)}%
- Top Revenue Categories: {', '.join(financial_data.get('top_categories', []))}
- Monthly Trend: {financial_data.get('trend', 'stable')}
- Outstanding Invoices: ${financial_data.get('outstanding_invoices', 0)}
- Inventory Value: ${financial_data.get('inventory_value', 0)}

Provide comprehensive financial insights and recommendations.
"""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=[types.Content(role="user", parts=[types.Part(text=prompt)])],
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                response_schema=FinancialInsight,
            ),
        )

        if response.text:
            data = json.loads(response.text)
            return FinancialInsight(**data).dict()
        else:
            raise ValueError("Empty response from model")

    except Exception as e:
        logging.error(f"Failed to generate financial insights: {e}")
        return {
            "insights": ["Unable to generate insights at this time."],
            "recommendations": ["Please review your financial data."],
            "risk_factors": ["System error occurred."],
            "opportunities": ["Try again later."]
        }


def chat_with_ai_assistant(user_message: str, business_context: Optional[Dict] = None) -> str:
    """AI-powered business assistant for answering queries."""
    if not client:
        return "AI assistant is not available. Please configure GEMINI_API_KEY to use this feature."
    
    try:
        system_prompt = (
            "You are a helpful business and accounting assistant. Answer questions about "
            "business operations, accounting, inventory management, and provide practical advice. "
            "Be concise, professional, and actionable in your responses."
        )

        context_info = ""
        if business_context:
            context_info = f"\n\nBusiness Context:\n{json.dumps(business_context, indent=2)}"

        prompt = f"{user_message}{context_info}"

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[types.Content(role="user", parts=[types.Part(text=prompt)])],
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
            ),
        )

        return response.text or "I'm having trouble processing that request. Please try again."

    except Exception as e:
        logging.error(f"Failed to get AI assistant response: {e}")
        return "I apologize, but I'm experiencing technical difficulties. Please try again later."


def generate_invoice_summary(invoice_data: Dict) -> str:
    """Generate intelligent invoice summaries."""
    if not client:
        return f"Invoice {invoice_data.get('invoice_number')} for {invoice_data.get('customer_name')} - ${invoice_data.get('total', 0)}"
    
    try:
        prompt = f"""
Generate a professional, concise summary for this invoice:

Invoice Number: {invoice_data.get('invoice_number')}
Customer: {invoice_data.get('customer_name')}
Total Amount: ${invoice_data.get('total', 0)}
Status: {invoice_data.get('status')}
Items: {len(invoice_data.get('items', []))} items
Due Date: {invoice_data.get('due_date')}

Create a brief, professional summary suitable for email or reports.
"""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )

        return response.text or f"Invoice {invoice_data.get('invoice_number')} for {invoice_data.get('customer_name')}"

    except Exception as e:
        logging.error(f"Failed to generate invoice summary: {e}")
        return f"Invoice {invoice_data.get('invoice_number')} - ${invoice_data.get('total', 0)}"


def forecast_product_demand(product_data: Dict, sales_history: List[Dict]) -> Dict:
    """AI-powered inventory demand forecasting based on historical sales data."""
    if not client:
        return {
            "product_name": product_data.get('name', 'Unknown'),
            "predicted_demand": 0,
            "confidence": 0.0,
            "reasoning": "AI features not available - GEMINI_API_KEY not configured",
            "recommended_reorder_quantity": 0,
            "trend": "unknown"
        }
    
    try:
        system_prompt = (
            "You are an inventory demand forecasting expert. Analyze the product's sales history "
            "and predict future demand. Consider seasonality, trends, and patterns. Provide accurate "
            "predictions with confidence scores and reorder quantity recommendations."
        )

        sales_summary = "\n".join([
            f"- Date: {sale.get('date')}, Quantity: {sale.get('quantity')}, Revenue: ${sale.get('revenue', 0)}"
            for sale in sales_history[-20:]
        ])

        prompt = f"""
Product: {product_data.get('name')}
Category: {product_data.get('category')}
Current Stock: {product_data.get('current_stock', 0)}
Reorder Level: {product_data.get('reorder_level', 0)}

Recent Sales History (last 20 transactions):
{sales_summary if sales_summary else "No recent sales data"}

Total Sales (all time): {len(sales_history)} transactions
Average Monthly Sales: {product_data.get('avg_monthly_sales', 0)} units

Predict the demand for the next 30 days and provide reorder recommendations.
"""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=[types.Content(role="user", parts=[types.Part(text=prompt)])],
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                response_schema=DemandForecast,
            ),
        )

        if response.text:
            data = json.loads(response.text)
            return DemandForecast(**data).dict()
        else:
            raise ValueError("Empty response from model")

    except Exception as e:
        logging.error(f"Failed to forecast demand: {e}")
        return {
            "product_name": product_data.get('name', 'Unknown'),
            "predicted_demand": 0,
            "confidence": 0.0,
            "reasoning": f"Error: {str(e)}",
            "recommended_reorder_quantity": 0,
            "trend": "unknown"
        }


def detect_transaction_fraud(transaction_data: Dict, user_history: List[Dict]) -> Dict:
    """AI-powered fraud detection for suspicious transactions."""
    if not client:
        return {
            "is_suspicious": False,
            "risk_score": 0.0,
            "reasons": ["AI features not available - GEMINI_API_KEY not configured"],
            "recommendations": ["Configure AI to enable fraud detection"]
        }
    
    try:
        system_prompt = (
            "You are a financial fraud detection expert. Analyze the transaction against the user's "
            "historical patterns and identify any suspicious activity. Consider amount, frequency, "
            "timing, and patterns. Provide a risk score (0-1) and specific reasons for any concerns."
        )

        history_summary = "\n".join([
            f"- Date: {t.get('date')}, Amount: ${t.get('amount')}, Type: {t.get('type')}, Category: {t.get('category')}"
            for t in user_history[-15:]
        ])

        prompt = f"""
Current Transaction:
- Amount: ${transaction_data.get('amount')}
- Type: {transaction_data.get('type')}
- Description: {transaction_data.get('description')}
- Category: {transaction_data.get('category', 'Not specified')}
- Time: {transaction_data.get('date')}

Recent Transaction History (last 15):
{history_summary if history_summary else "No transaction history"}

Average Transaction Amount: ${transaction_data.get('avg_amount', 0)}
Typical Categories: {', '.join(transaction_data.get('typical_categories', []))}

Analyze this transaction for fraud or suspicious activity.
"""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=[types.Content(role="user", parts=[types.Part(text=prompt)])],
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                response_schema=FraudAnalysis,
            ),
        )

        if response.text:
            data = json.loads(response.text)
            return FraudAnalysis(**data).dict()
        else:
            raise ValueError("Empty response from model")

    except Exception as e:
        logging.error(f"Failed to detect fraud: {e}")
        return {
            "is_suspicious": False,
            "risk_score": 0.0,
            "reasons": [f"Error: {str(e)}"],
            "recommendations": ["Unable to analyze at this time"]
        }


def forecast_cash_flow(financial_data: Dict) -> Dict:
    """AI-powered cash flow forecasting for next 30, 60, and 90 days."""
    if not client:
        return {
            "next_30_days": 0.0,
            "next_60_days": 0.0,
            "next_90_days": 0.0,
            "trend": "unknown",
            "insights": ["AI features not available - GEMINI_API_KEY not configured"],
            "warnings": ["Configure AI to enable cash flow forecasting"]
        }
    
    try:
        system_prompt = (
            "You are a financial forecasting expert. Analyze the business's financial data "
            "and predict cash flow for the next 30, 60, and 90 days. Consider revenue trends, "
            "expenses, outstanding invoices, and seasonal patterns. Provide accurate predictions "
            "with insights and warnings."
        )

        prompt = f"""
Current Financial Status:
- Current Cash Balance: ${financial_data.get('current_balance', 0)}
- Monthly Revenue (avg): ${financial_data.get('avg_monthly_revenue', 0)}
- Monthly Expenses (avg): ${financial_data.get('avg_monthly_expenses', 0)}
- Outstanding Invoices: ${financial_data.get('outstanding_invoices', 0)}
- Upcoming Bills: ${financial_data.get('upcoming_bills', 0)}
- Revenue Trend: {financial_data.get('revenue_trend', 'stable')}
- Expense Trend: {financial_data.get('expense_trend', 'stable')}

Recent Monthly Performance:
{financial_data.get('monthly_summary', 'No data available')}

Forecast cash flow for the next 30, 60, and 90 days.
"""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=[types.Content(role="user", parts=[types.Part(text=prompt)])],
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
                response_schema=CashFlowForecast,
            ),
        )

        if response.text:
            data = json.loads(response.text)
            return CashFlowForecast(**data).dict()
        else:
            raise ValueError("Empty response from model")

    except Exception as e:
        logging.error(f"Failed to forecast cash flow: {e}")
        return {
            "next_30_days": 0.0,
            "next_60_days": 0.0,
            "next_90_days": 0.0,
            "trend": "unknown",
            "insights": [f"Error: {str(e)}"],
            "warnings": ["Unable to generate forecast at this time"]
        }


def generate_smart_alerts(business_data: Dict) -> List[Dict]:
    """Generate AI-powered smart alerts based on business patterns and anomalies."""
    if not client:
        return [
            {
                "alert_type": "ai_unavailable",
                "priority": "low",
                "message": "AI features not available - GEMINI_API_KEY not configured",
                "action_items": ["Configure GEMINI_API_KEY to enable smart alerts"]
            }
        ]
    
    try:
        system_prompt = (
            "You are a business intelligence assistant. Analyze the business data and generate "
            "smart, actionable alerts for important events, anomalies, opportunities, or risks. "
            "Prioritize alerts as 'high', 'medium', or 'low' and provide specific action items."
        )

        prompt = f"""
Business Summary:
- Total Revenue (this month): ${business_data.get('monthly_revenue', 0)}
- Total Expenses (this month): ${business_data.get('monthly_expenses', 0)}
- Profit Margin: {business_data.get('profit_margin', 0)}%
- Low Stock Items: {business_data.get('low_stock_count', 0)}
- Overdue Invoices: {business_data.get('overdue_invoices_count', 0)} (${business_data.get('overdue_amount', 0)})
- Cash Flow Status: {business_data.get('cash_flow_status', 'normal')}
- Recent Anomalies: {business_data.get('anomalies', 'None detected')}
- Growth Rate: {business_data.get('growth_rate', 0)}%

Recent Trends:
{business_data.get('trend_summary', 'No significant trends')}

Generate 3-5 smart alerts with action items for the business owner.
"""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[types.Content(role="user", parts=[types.Part(text=prompt)])],
            config=types.GenerateContentConfig(
                system_instruction=system_prompt + " Return a JSON array of alerts.",
                response_mime_type="application/json",
            ),
        )

        if response.text:
            alerts_data = json.loads(response.text)
            if isinstance(alerts_data, dict) and 'alerts' in alerts_data:
                return alerts_data['alerts']
            elif isinstance(alerts_data, list):
                return [SmartAlert(**alert).dict() for alert in alerts_data]
            else:
                return []
        else:
            raise ValueError("Empty response from model")

    except Exception as e:
        logging.error(f"Failed to generate smart alerts: {e}")
        return [
            {
                "alert_type": "system_error",
                "priority": "low",
                "message": "Unable to generate smart alerts at this time",
                "action_items": ["Try again later"]
            }
        ]
