import pytest
from datetime import datetime, timedelta
from backend.models import RecurringInvoice, RecurrenceFrequency, Customer


class TestRecurringInvoiceRoutes:
    def test_create_recurring_invoice(self, client, db, auth_headers):
        customer = Customer(name="Test Customer", email="customer@test.com")
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        response = client.post(
            "/api/recurring-invoices/",
            headers=auth_headers,
            json={
                "customer_id": customer.id,
                "frequency": "MONTHLY",
                "start_date": datetime.utcnow().isoformat(),
                "next_invoice_date": (datetime.utcnow() + timedelta(days=30)).isoformat(),
                "amount": 100.00,
                "is_active": True
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["customer_id"] == customer.id
        assert data["frequency"] == "MONTHLY"
    
    def test_create_recurring_invoice_unauthorized(self, client):
        response = client.post(
            "/api/recurring-invoices/",
            json={"customer_id": 1, "amount": 100}
        )
        assert response.status_code == 401
    
    def test_toggle_recurring_invoice(self, client, db, auth_headers):
        customer = Customer(name="Test Customer", email="test@test.com")
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        recurring = RecurringInvoice(
            customer_id=customer.id,
            frequency=RecurrenceFrequency.MONTHLY,
            start_date=datetime.utcnow(),
            next_invoice_date=datetime.utcnow() + timedelta(days=30),
            amount=200.00,
            is_active=True
        )
        db.add(recurring)
        db.commit()
        db.refresh(recurring)
        
        response = client.patch(
            f"/api/recurring-invoices/{recurring.id}/toggle",
            headers=auth_headers,
            json={"is_active": False}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["is_active"] is False
