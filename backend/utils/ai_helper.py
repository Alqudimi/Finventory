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
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))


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


def categorize_transaction(description: str, amount: float, transaction_type: str) -> Dict:
    """Use AI to automatically categorize a transaction."""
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
