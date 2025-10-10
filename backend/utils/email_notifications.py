from typing import List, Optional
from datetime import datetime
import os

class EmailConfig:
    SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    FROM_EMAIL = os.getenv("FROM_EMAIL", "noreply@company.com")
    FROM_NAME = os.getenv("FROM_NAME", "Accounting System")

def send_invoice_email(
    to_email: str,
    invoice_number: str,
    customer_name: str,
    total_amount: float,
    due_date: datetime,
    pdf_attachment: Optional[bytes] = None
) -> bool:
    subject = f"Invoice {invoice_number} - {customer_name}"
    body = f"""
    Dear {customer_name},
    
    Please find attached your invoice {invoice_number}.
    
    Total Amount: ${total_amount:.2f}
    Due Date: {due_date.strftime('%B %d, %Y')}
    
    Thank you for your business!
    
    Best regards,
    Accounting Team
    """
    
    print(f"[EMAIL] Would send invoice to {to_email}")
    print(f"[EMAIL] Subject: {subject}")
    print(f"[EMAIL] Body preview: {body[:100]}...")
    return True

def send_low_stock_alert(
    to_emails: List[str],
    product_name: str,
    current_stock: int,
    reorder_level: int
) -> bool:
    subject = f"Low Stock Alert: {product_name}"
    body = f"""
    Low Stock Alert!
    
    Product: {product_name}
    Current Stock: {current_stock}
    Reorder Level: {reorder_level}
    
    Please restock this item soon.
    
    Inventory Management System
    """
    
    for email in to_emails:
        print(f"[EMAIL] Would send low stock alert to {email}")
    return True

def send_payment_confirmation(
    to_email: str,
    payment_amount: float,
    payment_method: str,
    reference_number: str
) -> bool:
    subject = "Payment Confirmation"
    body = f"""
    Payment Received Successfully!
    
    Amount: ${payment_amount:.2f}
    Payment Method: {payment_method}
    Reference: {reference_number}
    
    Thank you for your payment!
    
    Accounting Team
    """
    
    print(f"[EMAIL] Would send payment confirmation to {to_email}")
    return True

def send_recurring_invoice_notification(
    to_email: str,
    invoice_number: str,
    amount: float
) -> bool:
    subject = f"Recurring Invoice Generated: {invoice_number}"
    body = f"""
    A new recurring invoice has been generated.
    
    Invoice Number: {invoice_number}
    Amount: ${amount:.2f}
    
    Please review and process this invoice.
    
    Accounting System
    """
    
    print(f"[EMAIL] Would send recurring invoice notification to {to_email}")
    return True
