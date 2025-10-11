import pytest
from datetime import datetime
from backend.utils.email_notifications import (
    send_invoice_email,
    send_low_stock_alert,
    send_payment_confirmation,
    send_recurring_invoice_notification
)


class TestEmailNotifications:
    def test_send_invoice_email(self):
        result = send_invoice_email(
            to_email="customer@test.com",
            invoice_number="INV-001",
            customer_name="Test Customer",
            total_amount=1000.00,
            due_date=datetime.utcnow()
        )
        
        assert result is True
    
    def test_send_invoice_email_with_attachment(self):
        result = send_invoice_email(
            to_email="customer@test.com",
            invoice_number="INV-002",
            customer_name="Test Customer",
            total_amount=500.00,
            due_date=datetime.utcnow(),
            pdf_attachment=b"fake pdf content"
        )
        
        assert result is True
    
    def test_send_low_stock_alert(self):
        result = send_low_stock_alert(
            to_emails=["manager@test.com", "inventory@test.com"],
            product_name="Test Product",
            current_stock=5,
            reorder_level=10
        )
        
        assert result is True
    
    def test_send_payment_confirmation(self):
        result = send_payment_confirmation(
            to_email="customer@test.com",
            payment_amount=250.00,
            payment_method="CASH",
            reference_number="PAY-001"
        )
        
        assert result is True
    
    def test_send_recurring_invoice_notification(self):
        result = send_recurring_invoice_notification(
            to_email="customer@test.com",
            invoice_number="REC-INV-001",
            amount=500.00
        )
        
        assert result is True
