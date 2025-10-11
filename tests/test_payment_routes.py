import pytest
from datetime import datetime, timedelta
from backend.models import Payment, PaymentMethod, PaymentStatus, Invoice, InvoiceStatus, Customer


class TestPaymentRoutes:
    def test_create_payment(self, client, auth_headers):
        response = client.post(
            "/api/payments/",
            headers=auth_headers,
            json={
                "amount": 500.00,
                "payment_method": "CASH",
                "payment_date": datetime.utcnow().isoformat(),
                "reference_number": "PAY-001",
                "status": "COMPLETED"
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["amount"] == 500.00
        assert data["payment_method"] == "CASH"
    
    def test_create_payment_for_invoice(self, client, db, auth_headers):
        customer = Customer(name="Test Customer", email="test@test.com")
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        invoice = Invoice(
            invoice_number="INV-PAY-001",
            customer_id=customer.id,
            status=InvoiceStatus.SENT,
            invoice_date=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=30),
            subtotal=1000.00,
            tax_amount=100.00,
            discount_amount=0.00,
            total=1100.00
        )
        db.add(invoice)
        db.commit()
        db.refresh(invoice)
        
        response = client.post(
            "/api/payments/",
            headers=auth_headers,
            json={
                "amount": 1100.00,
                "payment_method": "BANK_TRANSFER",
                "payment_date": datetime.utcnow().isoformat(),
                "reference_number": "PAY-INV-001",
                "status": "COMPLETED",
                "invoice_id": invoice.id
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["invoice_id"] == invoice.id
    
    def test_get_payments(self, client, db, auth_headers):
        payments = [
            Payment(amount=100.00, payment_method=PaymentMethod.CASH, 
                   payment_date=datetime.utcnow(), reference_number="P1", status=PaymentStatus.COMPLETED),
            Payment(amount=200.00, payment_method=PaymentMethod.CARD,
                   payment_date=datetime.utcnow(), reference_number="P2", status=PaymentStatus.COMPLETED)
        ]
        db.add_all(payments)
        db.commit()
        
        response = client.get("/api/payments/", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2
    
    def test_get_payment_by_id(self, client, db, auth_headers):
        payment = Payment(
            amount=350.00,
            payment_method=PaymentMethod.CASH,
            payment_date=datetime.utcnow(),
            reference_number="PAY-TEST",
            status=PaymentStatus.COMPLETED
        )
        db.add(payment)
        db.commit()
        db.refresh(payment)
        
        response = client.get(f"/api/payments/{payment.id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == payment.id
    
    def test_update_payment_status(self, client, db, auth_headers):
        payment = Payment(
            amount=500.00,
            payment_method=PaymentMethod.BANK_TRANSFER,
            payment_date=datetime.utcnow(),
            reference_number="PAY-PENDING",
            status=PaymentStatus.PENDING
        )
        db.add(payment)
        db.commit()
        db.refresh(payment)
        
        response = client.patch(
            f"/api/payments/{payment.id}/status",
            headers=auth_headers,
            json={"status": "COMPLETED"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "COMPLETED"
